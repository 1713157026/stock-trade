import argparse
import os
import sys
import io
from data_fetcher import fetch_stock_data, get_default_date_range, generate_sample_data
from strategies import run_all_strategies
from metrics import calculate_all_metrics, format_metrics
from visualization import plot_cumulative_returns

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="美股历史数据分析与交易策略回测")
    parser.add_argument("--ticker", type=str, default="AAPL", help="股票代码，默认 AAPL")
    parser.add_argument("--start", type=str, default=None, help="开始日期，格式 YYYY-MM-DD")
    parser.add_argument("--end", type=str, default=None, help="结束日期，格式 YYYY-MM-DD")
    parser.add_argument("--period", type=str, default="3y", help="时间周期，默认 3y")
    parser.add_argument("--commission", type=float, default=0.001, help="手续费率，默认 0.1%")
    parser.add_argument("--risk-free", type=float, default=0.02, help="无风险利率，默认 2%")
    parser.add_argument("--save", action="store_true", help="是否保存图表")
    parser.add_argument("--output", type=str, default="output", help="输出目录，默认 output")
    parser.add_argument("--sample", action="store_true", help="使用示例数据（用于测试）")

    args = parser.parse_args()

    print("=" * 60)
    print(f"股票代码: {args.ticker}")
    print(f"手续费率: {args.commission * 100:.2f}%")
    print(f"无风险利率: {args.risk_free * 100:.2f}%")
    print("=" * 60)

    print("\n正在获取股票数据...")
    if args.sample:
        print("使用示例数据模式")
        data = generate_sample_data(args.ticker, start_date=args.start, end_date=args.end, period=args.period)
    else:
        try:
            if args.start and args.end:
                data = fetch_stock_data(args.ticker, start_date=args.start, end_date=args.end)
                print(f"数据区间: {args.start} 至 {args.end}")
            else:
                data = fetch_stock_data(args.ticker, period=args.period)
                print(f"数据周期: {args.period}")
        except Exception as e:
            print(f"获取真实数据失败: {e}")
            print("切换到示例数据模式...")
            data = generate_sample_data(args.ticker, start_date=args.start, end_date=args.end, period=args.period)
            args.ticker = args.ticker + "_SAMPLE"

    print(f"数据条数: {len(data)}")
    print(f"数据日期范围: {data.index[0].strftime('%Y-%m-%d')} 至 {data.index[-1].strftime('%Y-%m-%d')}")

    print("\n正在运行交易策略...")
    strategies = run_all_strategies(data, commission_rate=args.commission)

    print("\n正在计算回测指标...")
    metrics_df = calculate_all_metrics(strategies, risk_free_rate=args.risk_free)
    formatted_metrics = format_metrics(metrics_df)

    print("\n" + "=" * 60)
    print("回测结果对比")
    print("=" * 60)
    print(formatted_metrics.to_string())
    print("=" * 60)

    if args.save:
        if not os.path.exists(args.output):
            os.makedirs(args.output)

        save_path = os.path.join(args.output, f"{args.ticker}_cumulative_returns.png")
        plot_cumulative_returns(strategies, args.ticker, save_path=save_path)

        metrics_csv_path = os.path.join(args.output, f"{args.ticker}_metrics.csv")
        metrics_df.to_csv(metrics_csv_path, encoding="utf-8-sig")
        print(f"指标数据已保存至: {metrics_csv_path}")
    else:
        import matplotlib.pyplot as plt
        plot_cumulative_returns(strategies, args.ticker)
        plt.show()

    return strategies, metrics_df


if __name__ == "__main__":
    main()
