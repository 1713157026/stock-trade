import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import matplotlib.dates as mdates
import plotly.graph_objects as go
from plotly.subplots import make_subplots

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

STRATEGY_COLORS = {
    "日内交易": "#FF6B6B",
    "隔夜交易": "#4ECDC4",
    "长期持有": "#45B7D1",
}


def plot_cumulative_returns(strategies, ticker, save_path=None):
    fig, ax = plt.subplots(figsize=(12, 6))

    colors = {
        "日内交易": "#FF6B6B",
        "隔夜交易": "#4ECDC4",
        "长期持有": "#45B7D1",
    }

    for name, df in strategies.items():
        ax.plot(
            df.index,
            df["cumulative_return"],
            label=name,
            color=colors.get(name, None),
            linewidth=2,
        )

    ax.axhline(y=1, color="gray", linestyle="--", alpha=0.5, label="盈亏平衡线")

    ax.set_title(f"{ticker} 各策略累计收益曲线", fontsize=14, fontweight="bold")
    ax.set_xlabel("日期", fontsize=12)
    ax.set_ylabel("累计收益倍数", fontsize=12)
    ax.legend(loc="best", fontsize=10)
    ax.grid(True, alpha=0.3)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"图表已保存至: {save_path}")

    return fig


def plot_drawdown(strategies, ticker, save_path=None):
    fig, ax = plt.subplots(figsize=(12, 6))

    colors = {
        "日内交易": "#FF6B6B",
        "隔夜交易": "#4ECDC4",
        "长期持有": "#45B7D1",
    }

    for name, df in strategies.items():
        cumulative = df["cumulative_return"]
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        ax.plot(
            df.index,
            drawdown,
            label=name,
            color=colors.get(name, None),
            linewidth=1.5,
        )

    ax.set_title(f"{ticker} 各策略回撤曲线", fontsize=14, fontweight="bold")
    ax.set_xlabel("日期", fontsize=12)
    ax.set_ylabel("回撤", fontsize=12)
    ax.legend(loc="best", fontsize=10)
    ax.grid(True, alpha=0.3)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"图表已保存至: {save_path}")

    return fig


def plot_daily_returns(strategies, ticker, save_path=None):
    fig, axes = plt.subplots(len(strategies), 1, figsize=(12, 4 * len(strategies)), sharex=True)

    colors = {
        "日内交易": "#FF6B6B",
        "隔夜交易": "#4ECDC4",
        "长期持有": "#45B7D1",
    }

    for idx, (name, df) in enumerate(strategies.items()):
        ax = axes[idx]
        ax.bar(
            df.index,
            df["daily_return"],
            color=colors.get(name, "blue"),
            alpha=0.7,
        )
        ax.set_title(f"{name} - 日收益率", fontsize=12)
        ax.set_ylabel("日收益率", fontsize=10)
        ax.grid(True, alpha=0.3)

    axes[-1].set_xlabel("日期", fontsize=12)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    plt.xticks(rotation=45)

    plt.suptitle(f"{ticker} 各策略日收益率分布", fontsize=14, fontweight="bold")
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"图表已保存至: {save_path}")

    return fig


def plot_cumulative_returns_plotly(strategies, ticker):
    fig = go.Figure()

    for name, df in strategies.items():
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df["cumulative_return"],
                mode="lines",
                name=name,
                line=dict(color=STRATEGY_COLORS.get(name, "#333333"), width=2),
                hovertemplate="日期: %{x|%Y-%m-%d}<br>累计收益: %{y:.4f}<extra></extra>",
            )
        )

    fig.add_hline(
        y=1,
        line_dash="dash",
        line_color="gray",
        annotation_text="盈亏平衡线",
        annotation_position="bottom right",
    )

    fig.update_layout(
        title=dict(text=f"{ticker} 各策略累计收益曲线", font=dict(size=16)),
        xaxis_title="日期",
        yaxis_title="累计收益倍数",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=500,
        margin=dict(l=40, r=40, t=80, b=40),
    )

    fig.update_xaxes(rangeslider_visible=True)

    return fig


def plot_drawdown_plotly(strategies, ticker):
    fig = go.Figure()

    for name, df in strategies.items():
        cumulative = df["cumulative_return"]
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=drawdown,
                mode="lines",
                name=name,
                line=dict(color=STRATEGY_COLORS.get(name, "#333333"), width=2),
                fill="tozeroy",
                opacity=0.3,
                hovertemplate="日期: %{x|%Y-%m-%d}<br>回撤: %{y:.2%}<extra></extra>",
            )
        )

    fig.update_layout(
        title=dict(text=f"{ticker} 各策略回撤曲线", font=dict(size=16)),
        xaxis_title="日期",
        yaxis_title="回撤",
        yaxis_tickformat=".2%",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=500,
        margin=dict(l=40, r=40, t=80, b=40),
    )

    fig.update_xaxes(rangeslider_visible=True)

    return fig


def plot_daily_returns_plotly(strategies, ticker):
    num_strategies = len(strategies)
    fig = make_subplots(
        rows=num_strategies,
        cols=1,
        shared_xaxes=True,
        subplot_titles=[f"{name} - 日收益率" for name in strategies.keys()],
        vertical_spacing=0.08,
    )

    for idx, (name, df) in enumerate(strategies.items()):
        colors = ["#2ECC71" if r >= 0 else "#E74C3C" for r in df["daily_return"]]

        fig.add_trace(
            go.Bar(
                x=df.index,
                y=df["daily_return"],
                marker_color=colors,
                name=name,
                showlegend=False,
                hovertemplate="日期: %{x|%Y-%m-%d}<br>收益率: %{y:.4%}<extra></extra>",
            ),
            row=idx + 1,
            col=1,
        )

        fig.update_yaxes(tickformat=".2%", row=idx + 1, col=1)

    fig.update_layout(
        title=dict(text=f"{ticker} 各策略日收益率分布", font=dict(size=16)),
        height=180 * num_strategies + 100,
        margin=dict(l=40, r=40, t=100, b=40),
        hovermode="x unified",
    )

    fig.update_xaxes(rangeslider_visible=True, row=num_strategies, col=1)

    return fig


def plot_metrics_radar_plotly(metrics_df):
    metrics_display = {
        "总收益率": "总收益率",
        "年化收益率": "年化收益率",
        "最大回撤": "最大回撤(反向)",
        "胜率": "胜率",
        "年化波动率": "波动率(反向)",
        "Sharpe Ratio": "夏普比率",
    }

    fig = go.Figure()

    for strategy_name in metrics_df.index:
        values = []
        for col in metrics_display.keys():
            val = metrics_df.loc[strategy_name, col]
            if col in ["最大回撤", "年化波动率"]:
                val = -abs(val)
            values.append(val)

        values.append(values[0])
        theta = list(metrics_display.values())
        theta.append(theta[0])

        fig.add_trace(
            go.Scatterpolar(
                r=values,
                theta=theta,
                fill="toself",
                name=strategy_name,
                line=dict(color=STRATEGY_COLORS.get(strategy_name, "#333333"), width=2),
                opacity=0.7,
            )
        )

    fig.update_layout(
        title=dict(text="策略综合指标雷达图", font=dict(size=16)),
        polar=dict(radialaxis=dict(visible=True, showticklabels=True)),
        height=550,
        margin=dict(l=40, r=40, t=80, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )

    return fig


def plot_price_candlestick_plotly(data, ticker):
    fig = go.Figure(
        data=[
            go.Candlestick(
                x=data.index,
                open=data["Open"],
                high=data["High"],
                low=data["Low"],
                close=data["Close"],
                name="K线",
                increasing_line_color="#2ECC71",
                decreasing_line_color="#E74C3C",
            )
        ]
    )

    fig.update_layout(
        title=dict(text=f"{ticker} 价格走势(K线图)", font=dict(size=16)),
        xaxis_title="日期",
        yaxis_title="价格",
        height=550,
        margin=dict(l=40, r=40, t=80, b=40),
        xaxis_rangeslider_visible=True,
    )

    return fig


def plot_returns_distribution_plotly(strategies, ticker):
    fig = go.Figure()

    for name, df in strategies.items():
        returns = df["daily_return"].dropna() * 100

        fig.add_trace(
            go.Histogram(
                x=returns,
                nbinsx=50,
                name=name,
                opacity=0.6,
                marker_color=STRATEGY_COLORS.get(name, "#333333"),
                hovertemplate="收益率区间: %{x:.2f}%<br>频数: %{y}<extra></extra>",
            )
        )

    fig.update_layout(
        title=dict(text=f"{ticker} 各策略日收益率分布直方图", font=dict(size=16)),
        xaxis_title="日收益率 (%)",
        yaxis_title="频数",
        barmode="overlay",
        height=500,
        margin=dict(l=40, r=40, t=80, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray",
        annotation_text="零收益",
        annotation_position="top right",
    )

    return fig
