import yfinance as yf
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta


def fetch_stock_data(ticker, start_date=None, end_date=None, period="3y", max_retries=3, retry_delay=5):
    for attempt in range(max_retries):
        try:
            if start_date and end_date:
                data = yf.download(ticker, start=start_date, end=end_date, progress=False)
            else:
                data = yf.download(ticker, period=period, progress=False)

            if not data.empty:
                break
        except Exception as e:
            print(f"第 {attempt + 1} 次获取数据失败: {e}")
            if attempt < max_retries - 1:
                print(f"等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                raise
    else:
        raise ValueError(f"无法获取 {ticker} 的数据，请检查股票代码是否正确或稍后再试。")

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
