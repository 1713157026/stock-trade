import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.dates as mdates

plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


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
