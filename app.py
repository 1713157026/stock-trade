import io
import os
import sys
from datetime import datetime

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
os.environ.setdefault("YF_DISABLE_TQM", "1")

import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS

from data_fetcher import fetch_stock_data, generate_sample_data
from strategies import run_all_strategies
from metrics import calculate_all_metrics

app = Flask(__name__)
CORS(app, ensure_ascii=False)
app.config["JSON_AS_ASCII"] = False


def dataframe_to_strategies_json(strategies):
    result = {}
    for name, df in strategies.items():
        daily_returns = []
        drawdowns = []
        
        cumulative = df["cumulative_return"]
        running_max = cumulative.expanding().max()
        drawdown_series = cumulative / running_max - 1
        
        for idx, (date, row) in enumerate(df.iterrows()):
            date_str = date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date)
            daily_returns.append({
                "date": date_str,
                "return": float(row["daily_return"]) if pd.notna(row["daily_return"]) else 0,
                "cumulative": float(row["cumulative_return"]) if pd.notna(row["cumulative_return"]) else 1,
            })
            drawdowns.append({
                "date": date_str,
                "drawdown": float(drawdown_series.iloc[idx]) if pd.notna(drawdown_series.iloc[idx]) else 0,
            })
        
        result[name] = {
            "dailyReturns": daily_returns,
            "drawdowns": drawdowns,
        }
    return result


def stock_data_to_json(stock_data):
    result = []
    for date, row in stock_data.iterrows():
        date_str = date.strftime("%Y-%m-%d") if hasattr(date, "strftime") else str(date)
        item = {
            "date": date_str,
        }
        if "Open" in row and pd.notna(row["Open"]):
            item["open"] = float(row["Open"])
        if "High" in row and pd.notna(row["High"]):
            item["high"] = float(row["High"])
        if "Low" in row and pd.notna(row["Low"]):
            item["low"] = float(row["Low"])
        if "Close" in row and pd.notna(row["Close"]):
            item["close"] = float(row["Close"])
        if "Volume" in row and pd.notna(row["Volume"]):
            item["volume"] = float(row["Volume"])
        result.append(item)
    return result


def metrics_to_json(metrics_df):
    result = {}
    for name, row in metrics_df.iterrows():
        result[name] = {
            "totalReturn": float(row["总收益率"]),
            "annualizedReturn": float(row["年化收益率"]),
            "maxDrawdown": float(row["最大回撤"]),
            "winRate": float(row["胜率"]),
            "annualizedVolatility": float(row["年化波动率"]),
            "sharpeRatio": float(row["Sharpe Ratio"]),
        }
    return result


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


@app.route("/api/backtest", methods=["POST"])
def backtest():
    try:
        data = request.get_json()
        
        ticker = data.get("ticker", "AAPL")
        start_date = data.get("startDate")
        end_date = data.get("endDate")
        period = data.get("period", "3y")
        commission_rate = float(data.get("commissionRate", 0.001))
        risk_free_rate = float(data.get("riskFreeRate", 0.02))
        use_sample = data.get("useSample", False)
        
        if use_sample:
            stock_data = generate_sample_data(
                ticker, start_date=start_date, end_date=end_date, period=period
            )
            ticker = ticker + "_SAMPLE"
        else:
            try:
                if start_date and end_date:
                    stock_data = fetch_stock_data(ticker, start_date=start_date, end_date=end_date)
                else:
                    stock_data = fetch_stock_data(ticker, period=period)
            except Exception as e:
                app.logger.warning(f"Failed to fetch real data: {e}, using sample data")
                stock_data = generate_sample_data(
                    ticker, start_date=start_date, end_date=end_date, period=period
                )
                ticker = ticker + "_SAMPLE"
        
        strategies = run_all_strategies(stock_data, commission_rate=commission_rate)
        metrics_df = calculate_all_metrics(strategies, risk_free_rate=risk_free_rate)
        
        strategies_json = dataframe_to_strategies_json(strategies)
        metrics_json = metrics_to_json(metrics_df)
        
        for name in strategies_json:
            if name in metrics_json:
                strategies_json[name]["metrics"] = metrics_json[name]
        
        date_start = stock_data.index[0]
        date_end = stock_data.index[-1]
        
        response = {
            "ticker": ticker,
            "dateRange": {
                "start": date_start.strftime("%Y-%m-%d") if hasattr(date_start, "strftime") else str(date_start),
                "end": date_end.strftime("%Y-%m-%d") if hasattr(date_end, "strftime") else str(date_end),
            },
            "dataCount": len(stock_data),
            "strategies": strategies_json,
            "stockData": stock_data_to_json(stock_data),
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload", methods=["POST"])
def upload_csv():
    try:
        if "file" not in request.files:
            return jsonify({"error": "未找到文件"}), 400
        
        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "未选择文件"}), 400
        
        commission_rate = float(request.form.get("commissionRate", 0.001))
        risk_free_rate = float(request.form.get("riskFreeRate", 0.02))
        
        file_content = file.read().decode("utf-8")
        df = pd.read_csv(io.StringIO(file_content))
        
        date_col = None
        for col in ["Date", "date", "DATE", "datetime", "DateTime"]:
            if col in df.columns:
                date_col = col
                break
        
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col)
        else:
            df.index = pd.to_datetime(df.index)
        
        required_cols = ["Open", "High", "Low", "Close", "Volume"]
        available_cols = [c for c in required_cols if c in df.columns]
        if not available_cols:
            return jsonify({"error": "CSV文件缺少必要的列 (Open, High, Low, Close, Volume)"}), 400
        
        stock_data = df[available_cols].copy()
        stock_data = stock_data.dropna()
        
        if len(stock_data) < 2:
            return jsonify({"error": "有效数据不足，至少需要2条记录"}), 400
        
        strategies = run_all_strategies(stock_data, commission_rate=commission_rate)
        metrics_df = calculate_all_metrics(strategies, risk_free_rate=risk_free_rate)
        
        strategies_json = dataframe_to_strategies_json(strategies)
        metrics_json = metrics_to_json(metrics_df)
        
        for name in strategies_json:
            if name in metrics_json:
                strategies_json[name]["metrics"] = metrics_json[name]
        
        ticker = os.path.splitext(file.filename)[0]
        date_start = stock_data.index[0]
        date_end = stock_data.index[-1]
        
        response = {
            "ticker": ticker,
            "dateRange": {
                "start": date_start.strftime("%Y-%m-%d") if hasattr(date_start, "strftime") else str(date_start),
                "end": date_end.strftime("%Y-%m-%d") if hasattr(date_end, "strftime") else str(date_end),
            },
            "dataCount": len(stock_data),
            "strategies": strategies_json,
            "stockData": stock_data_to_json(stock_data),
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": f"处理CSV文件失败: {str(e)}"}), 500


@app.route("/api/formulas", methods=["GET"])
def get_formulas():
    formulas = {
        "strategies": [
            {
                "name": "日内交易",
                "description": "每日开盘买入，收盘卖出，持仓时间为一个交易日",
                "formula": "日收益率 = (收盘价 / 开盘价) × (1 - 手续费率)² - 1",
                "color": "#FF6B6B",
            },
            {
                "name": "隔夜交易",
                "description": "每日收盘买入，次日开盘卖出，持仓时间为隔夜",
                "formula": "日收益率 = (次日开盘价 / 当日收盘价) × (1 - 手续费率)² - 1",
                "color": "#4ECDC4",
            },
            {
                "name": "长期持有",
                "description": "期初买入并持有至期末，期间不进行交易",
                "formula": "累计收益 = 期末收盘价 / 期初收盘价 × (1 - 手续费率)²",
                "color": "#45B7D1",
            },
        ],
        "metrics": [
            {
                "name": "总收益率",
                "description": "策略在整个回测期间的总收益",
                "formula": "总收益率 = 期末累计收益 - 1",
            },
            {
                "name": "年化收益率",
                "description": "将总收益率换算为年度收益率",
                "formula": "年化收益率 = (1 + 总收益率)^(1/年数) - 1",
            },
            {
                "name": "最大回撤",
                "description": "策略从峰值到谷值的最大跌幅，衡量风险",
                "formula": "最大回撤 = min(累计收益 / 历史最高累计收益 - 1)",
            },
            {
                "name": "胜率",
                "description": "盈利交易日占总交易日的比例",
                "formula": "胜率 = 盈利天数 / 总交易日数",
            },
            {
                "name": "年化波动率",
                "description": "日收益率的年化标准差，衡量收益的波动程度",
                "formula": "年化波动率 = 日收益率标准差 × √252",
            },
            {
                "name": "Sharpe Ratio",
                "description": "单位风险所获得的超额收益，越高越好",
                "formula": "夏普比率 = (年化收益率 - 无风险利率) / 年化波动率",
            },
        ],
    }
    return jsonify(formulas)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
