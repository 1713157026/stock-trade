import yfinance as yf
import pandas as pd
import numpy as np
import time
import io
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


def validate_stock_data(df):
    errors = []
    warnings = []

    if df is None or df.empty:
        errors.append("数据为空，请检查文件内容")
        return errors, warnings

    required_cols = ["Open", "High", "Low", "Close", "Volume"]
    existing_cols = [c for c in required_cols if c in df.columns]
    missing_cols = [c for c in required_cols if c not in df.columns]

    if missing_cols:
        errors.append(f"缺少必要列: {', '.join(missing_cols)}。请确保数据包含: {', '.join(required_cols)}")

    if df.index.name != "Date" and "Date" not in df.columns:
        errors.append("缺少日期列 (Date)，请确保数据包含日期索引或 Date 列")

    numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
    for col in existing_cols:
        if not pd.api.types.is_numeric_dtype(df[col]):
            try:
                df[col] = pd.to_numeric(df[col], errors="coerce")
                warnings.append(f"列 {col} 已自动转换为数值类型")
            except Exception:
                errors.append(f"列 {col} 包含非数值数据，无法转换")

    price_cols = ["Open", "High", "Low", "Close"]
    existing_price_cols = [c for c in price_cols if c in df.columns]
    for col in existing_price_cols:
        if (df[col] <= 0).any():
            errors.append(f"列 {col} 包含零值或负值，价格数据必须为正数")

    if all(c in df.columns for c in ["High", "Low"]):
        if (df["High"] < df["Low"]).any():
            errors.append("存在 High < Low 的数据行，请检查最高价和最低价")

    if all(c in df.columns for c in ["High", "Close"]):
        if (df["High"] < df["Close"]).any():
            warnings.append("存在 High < Close 的数据行，建议检查数据")

    if all(c in df.columns for c in ["Low", "Close"]):
        if (df["Low"] > df["Close"]).any():
            warnings.append("存在 Low > Close 的数据行，建议检查数据")

    if df.isnull().any().any():
        null_count = df.isnull().sum().sum()
        warnings.append(f"数据中存在 {null_count} 个空值，将被自动删除")
        df = df.dropna()

    if len(df) < 10:
        warnings.append(f"数据量较少（仅 {len(df)} 条），回测结果可能不具代表性")

    return errors, warnings


def load_uploaded_data(file, filename=None):
    """
    加载用户上传的CSV或Excel文件
    """
    try:
        if filename:
            file_ext = filename.split(".")[-1].lower()
        else:
            file_ext = "csv"

        if file_ext in ["xlsx", "xls"]:
            df = pd.read_excel(file, engine="openpyxl")
        else:
            content = file.read().decode("utf-8-sig") if hasattr(file, "read") else file
            df = pd.read_csv(io.StringIO(content) if isinstance(content, str) else content)

        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"])
            df = df.set_index("Date")
        else:
            df.index = pd.to_datetime(df.index)

        df = df.sort_index()

        errors, warnings = validate_stock_data(df)
        return df, errors, warnings

    except Exception as e:
        return None, [f"文件解析失败: {str(e)}"], []


def filter_data_by_date(data, start_date=None, end_date=None):
    """
    根据日期范围筛选数据
    """
    df = data.copy()

    if start_date:
        start = pd.to_datetime(start_date)
        df = df[df.index >= start]

    if end_date:
        end = pd.to_datetime(end_date)
        df = df[df.index <= end]

    return df


POPULAR_TICKERS = [
    ("AAPL", "苹果公司 (Apple)"),
    ("MSFT", "微软 (Microsoft)"),
    ("GOOGL", "谷歌 (Alphabet)"),
    ("AMZN", "亚马逊 (Amazon)"),
    ("NVDA", "英伟达 (NVIDIA)"),
    ("META", "Meta (Facebook)"),
    ("TSLA", "特斯拉 (Tesla)"),
    ("BRK-B", "伯克希尔·哈撒韦"),
    ("JPM", "摩根大通"),
    ("V", "Visa"),
    ("JNJ", "强生"),
    ("WMT", "沃尔玛"),
    ("PG", "宝洁"),
    ("MA", "万事达"),
    ("UNH", "联合健康"),
    ("HD", "家得宝"),
    ("DIS", "迪士尼"),
    ("BAC", "美国银行"),
    ("NFLX", "奈飞"),
    ("ADBE", "奥多比"),
    ("BABA", "阿里巴巴"),
    ("JD", "京东"),
    ("PDD", "拼多多"),
    ("BIDU", "百度"),
    ("NIO", "蔚来"),
    ("LI", "理想汽车"),
    ("XPEV", "小鹏汽车"),
    ("TCEHY", "腾讯"),
    ("NTES", "网易"),
    ("^GSPC", "标普500指数"),
    ("^DJI", "道琼斯指数"),
    ("^IXIC", "纳斯达克指数"),
]


if __name__ == "__main__":
    ticker = "AAPL"
    data = fetch_stock_data(ticker)
    print(f"获取 {ticker} 数据成功，共 {len(data)} 条记录")
    print(data.head())
