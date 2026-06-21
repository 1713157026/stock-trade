import pandas as pd
import numpy as np


def total_return(df):
    return df["cumulative_return"].iloc[-1] - 1


def annualized_return(df):
    total_ret = total_return(df)
    years = len(df) / 252
    return (1 + total_ret) ** (1 / years) - 1


def max_drawdown(df):
    cumulative = df["cumulative_return"]
    running_max = cumulative.expanding().max()
    drawdown = cumulative / running_max - 1
    return drawdown.min()


def win_rate(df):
    daily_returns = df["daily_return"]
    wins = (daily_returns > 0).sum()
    total = len(daily_returns)
    return wins / total if total > 0 else 0


def annualized_volatility(df):
    daily_returns = df["daily_return"]
    return daily_returns.std() * np.sqrt(252)


def sharpe_ratio(df, risk_free_rate=0.02):
    ann_return = annualized_return(df)
    ann_vol = annualized_volatility(df)
    return (ann_return - risk_free_rate) / ann_vol if ann_vol > 0 else 0


def calculate_metrics(df, strategy_name, risk_free_rate=0.02):
    metrics = {
        "策略名称": strategy_name,
        "总收益率": total_return(df),
        "年化收益率": annualized_return(df),
        "最大回撤": max_drawdown(df),
        "胜率": win_rate(df),
        "年化波动率": annualized_volatility(df),
        "Sharpe Ratio": sharpe_ratio(df, risk_free_rate),
    }
    return metrics


def calculate_all_metrics(strategies, risk_free_rate=0.02):
    all_metrics = []
    for name, df in strategies.items():
        metrics = calculate_metrics(df, name, risk_free_rate)
        all_metrics.append(metrics)

    metrics_df = pd.DataFrame(all_metrics)
    metrics_df = metrics_df.set_index("策略名称")
    return metrics_df


def format_metrics(metrics_df):
    formatted = metrics_df.copy()
    formatted["总收益率"] = formatted["总收益率"].apply(lambda x: f"{x*100:.2f}%")
    formatted["年化收益率"] = formatted["年化收益率"].apply(lambda x: f"{x*100:.2f}%")
    formatted["最大回撤"] = formatted["最大回撤"].apply(lambda x: f"{x*100:.2f}%")
    formatted["胜率"] = formatted["胜率"].apply(lambda x: f"{x*100:.2f}%")
    formatted["年化波动率"] = formatted["年化波动率"].apply(lambda x: f"{x*100:.2f}%")
    formatted["Sharpe Ratio"] = formatted["Sharpe Ratio"].apply(lambda x: f"{x:.2f}")
    return formatted
