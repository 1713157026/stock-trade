import os
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import tempfile
import shutil

tmp_dir = tempfile.gettempdir()
yf_cache_dir = os.path.join(tmp_dir, "yfinance_cache_v2")
try:
    os.makedirs(yf_cache_dir, exist_ok=True)
except Exception:
    pass

old_env_cache = os.environ.get("XDG_CACHE_HOME")
if sys.platform == "win32":
    local_app_data = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
    alt_cache = os.path.join(local_app_data, "yfinance", "cache")
    try:
        os.makedirs(alt_cache, exist_ok=True)
        yf_cache_dir = alt_cache
    except Exception:
        pass

os.environ["XDG_CACHE_HOME"] = yf_cache_dir
os.environ["YF_DISABLE_TQM"] = "1"

try:
    import requests_cache
    requests_cache.install_cache = lambda *a, **kw: None
except Exception:
    pass

import yfinance as yf
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta


def _safe_print(msg):
    try:
        print(msg.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))
    except Exception:
        try:
            print(msg, encoding="utf-8", errors="replace")
        except Exception:
            pass


def fetch_stock_data(ticker, start_date=None, end_date=None, period="3y", max_retries=3, retry_delay=5):
    for attempt in range(max_retries):
        try:
            if start_date and end_date:
                data = yf.download(
                    ticker, start=start_date, end=end_date, progress=False, timeout=30
                )
            else:
                data = yf.download(ticker, period=period, progress=False, timeout=30)

            if not data.empty:
                break
        except Exception as e:
            _safe_print(f"Attempt {attempt + 1} failed: {e}")
            if "database" in str(e).lower() or "sqlite" in str(e).lower():
                try:
                    db_path = os.path.join(yf_cache_dir, "py-yfinance")
                    if os.path.exists(db_path):
                        shutil.rmtree(db_path, ignore_errors=True)
                    _safe_print("Cleared yfinance cache due to database error")
                except Exception:
                    pass
                time.sleep(1)
            if attempt < max_retries - 1:
                _safe_print(f"Waiting {retry_delay}s before retry...")
                time.sleep(retry_delay)
            else:
                raise ValueError(f"Failed to fetch data for {ticker}. Please check the ticker symbol.")
    else:
        raise ValueError(f"Failed to fetch data for {ticker}. Please check the ticker symbol.")

    if "Open" in data.columns.get_level_values(0):
        data = data.xs(ticker, axis=1, level=1) if isinstance(data.columns, pd.MultiIndex) else data

    required_cols = ["Open", "High", "Low", "Close", "Volume"]
    available_cols = [c for c in required_cols if c in data.columns]
    data = data[available_cols].copy()
    data = data.dropna()

    return data


def generate_sample_data(ticker="SAMPLE", start_date=None, end_date=None, period="3y"):
    if start_date and end_date:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
    else:
        end = datetime.now()
        years = int(period.replace("y", "")) if "y" in period else 3
        start = end - timedelta(days=years * 365)

    dates = pd.bdate_range(start=start, end=end)
    n = len(dates)

    np.random.seed(42)
    initial_price = 100.0
    daily_returns = np.random.normal(0.0005, 0.02, n)

    close_prices = initial_price * np.cumprod(1 + daily_returns)
    open_prices = close_prices * (1 + np.random.normal(0, 0.005, n))
    high_prices = np.maximum(open_prices, close_prices) * (1 + np.abs(np.random.normal(0, 0.01, n)))
    low_prices = np.minimum(open_prices, close_prices) * (1 - np.abs(np.random.normal(0, 0.01, n)))
    volumes = np.random.randint(1000000, 10000000, n)

    data = pd.DataFrame(
        {
            "Open": open_prices,
            "High": high_prices,
            "Low": low_prices,
            "Close": close_prices,
            "Volume": volumes,
        },
        index=dates,
    )
    data.index.name = "Date"

    return data


def get_default_date_range(years=3):
    end_date = datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.now() - timedelta(days=years * 365)).strftime("%Y-%m-%d")
    return start_date, end_date


if __name__ == "__main__":
    ticker = "AAPL"
    data = fetch_stock_data(ticker)
    print(f"获取 {ticker} 数据成功，共 {len(data)} 条记录")
    print(data.head())
