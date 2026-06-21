import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os
import io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_fetcher import (
    fetch_stock_data,
    generate_sample_data,
    load_uploaded_data,
    filter_data_by_date,
    get_default_date_range,
    POPULAR_TICKERS,
)
from strategies import run_all_strategies
from metrics import calculate_all_metrics, format_metrics
from visualization import (
    plot_cumulative_returns_plotly,
    plot_drawdown_plotly,
    plot_daily_returns_plotly,
    plot_metrics_radar_plotly,
    plot_price_candlestick_plotly,
    plot_returns_distribution_plotly,
    STRATEGY_COLORS,
)

st.set_page_config(
    page_title="股票策略回测可视化平台",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    h1 {
        color: #1f4e79;
    }
    h2 {
        color: #2e75b6;
    }
    h3 {
        color: #3c8dbc;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 10px;
        border-radius: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state():
    if "data" not in st.session_state:
        st.session_state.data = None
    if "ticker_name" not in st.session_state:
        st.session_state.ticker_name = None
    if "strategies" not in st.session_state:
        st.session_state.strategies = None
    if "metrics_df" not in st.session_state:
        st.session_state.metrics_df = None
    if "run_clicked" not in st.session_state:
        st.session_state.run_clicked = False


def run_backtest(data, ticker_name, commission_rate, risk_free_rate):
    strategies = run_all_strategies(data, commission_rate=commission_rate)
    metrics_df = calculate_all_metrics(strategies, risk_free_rate=risk_free_rate)
    return strategies, metrics_df


def render_sidebar():
    with st.sidebar:
        st.header("⚙️ 配置面板")

        st.subheader("📊 数据来源")
        data_source = st.radio(
            "选择数据来源",
            ["🌐 在线股票数据", "📁 上传本地文件", "🎲 使用示例数据"],
            index=0,
            label_visibility="collapsed",
        )

        ticker_name = "SAMPLE"
        data = None

        if data_source == "🌐 在线股票数据":
            st.markdown("---")
            st.subheader("🏢 选择公司/股票")
            use_custom_ticker = st.checkbox("手动输入股票代码", value=False)
            if use_custom_ticker:
                selected_ticker = st.text_input("输入股票代码 (如 AAPL)", value="AAPL").upper().strip()
            else:
                ticker_options = [f"{code} - {name}" for code, name in POPULAR_TICKERS]
                selected = st.selectbox("选择热门股票", ticker_options, index=0)
                selected_ticker = selected.split(" - ")[0]
            ticker_name = selected_ticker

        elif data_source == "📁 上传本地文件":
            st.markdown("---")
            st.subheader("📂 上传数据文件")
            st.info(
                "支持 CSV / Excel 文件格式\n\n"
                "必须包含列: Date, Open, High, Low, Close, Volume\n\n"
                "Date 列作为日期，格式为 YYYY-MM-DD"
            )
            uploaded_file = st.file_uploader(
                "拖拽文件到此处或点击选择",
                type=["csv", "xlsx", "xls"],
                help="文件需包含必要的OHLCV数据列",
            )

            custom_name = st.text_input("数据名称 (用于图表显示)", value="MY_DATA")
            ticker_name = custom_name.upper() if custom_name else "UPLOADED_DATA"

            if uploaded_file is not None:
                with st.spinner("正在解析文件..."):
                    df, errors, warnings = load_uploaded_data(
                        uploaded_file, filename=uploaded_file.name
                    )
                    if errors:
                        for err in errors:
                            st.error(f"❌ {err}")
                    if warnings:
                        for warn in warnings:
                            st.warning(f"⚠️ {warn}")
                    if df is not None and not errors:
                        data = df
                        st.success(f"✅ 成功加载数据，共 {len(df)} 条记录")

        elif data_source == "🎲 使用示例数据":
            st.markdown("---")
            st.subheader("🎲 示例数据设置")
            sample_ticker = st.text_input("示例数据标签", value="SAMPLE_STOCK")
            ticker_name = sample_ticker.upper()

        st.markdown("---")
        st.subheader("📅 日期范围")
        default_start, default_end = get_default_date_range(years=3)
        date_mode = st.radio("日期选择模式", ["快速选择", "自定义日期"], horizontal=True)

        if date_mode == "快速选择":
            period = st.selectbox(
                "选择时间周期",
                ["1mo", "3mo", "6mo", "1y", "2y", "3y", "5y", "10y"],
                index=5,
            )
            start_date = None
            end_date = None
        else:
            d_min = datetime(2000, 1, 1).date()
            d_max = datetime.now().date()
            s_date = (datetime.now() - timedelta(days=3 * 365)).date()
            e_date = datetime.now().date()
            date_range = st.date_input(
                "选择开始和结束日期",
                value=(s_date, e_date),
                min_value=d_min,
                max_value=d_max,
            )
            if len(date_range) == 2:
                start_date = date_range[0].strftime("%Y-%m-%d")
                end_date = date_range[1].strftime("%Y-%m-%d")
            else:
                start_date = None
                end_date = None
            period = None

        st.markdown("---")
        st.subheader("💰 费率与参数设置")

        commission_rate = st.slider(
            "手续费率 (%)",
            min_value=0.0,
            max_value=2.0,
            value=0.1,
            step=0.01,
            format="%.2f%%",
            help="每笔交易的手续费占交易额的百分比（买卖各收一次）",
        ) / 100.0

        risk_free_rate = st.slider(
            "无风险利率 (%)",
            min_value=0.0,
            max_value=10.0,
            value=2.0,
            step=0.1,
            format="%.1f%%",
            help="用于计算Sharpe比率，通常取国债收益率",
        ) / 100.0

        st.markdown("---")

        run_button = st.button("🚀 开始回测分析", type="primary", use_container_width=True)

        return {
            "data_source": data_source,
            "ticker": ticker_name,
            "selected_ticker": selected_ticker if data_source == "🌐 在线股票数据" else None,
            "uploaded_data": data,
            "period": period,
            "start_date": start_date,
            "end_date": end_date,
            "commission_rate": commission_rate,
            "risk_free_rate": risk_free_rate,
            "run_button": run_button,
        }


def render_header():
    st.title("📈 股票策略回测可视化平台")
    st.markdown(
        "对比分析 **日内交易**、**隔夜交易**、**长期持有** 三种策略的历史表现"
    )
    st.markdown("---")


def render_strategy_descriptions():
    with st.expander("📖 查看策略计算公式说明", expanded=False):
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(
                f"""
                <div style="border-left:4px solid {STRATEGY_COLORS['日内交易']}; padding-left:12px;">
                <h4 style="color:{STRATEGY_COLORS['日内交易']};">🔴 日内交易策略</h4>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                **交易逻辑：**
                - 每日开盘买入，收盘卖出
                - 每天完成一次完整的买卖循环

                **计算公式：**
                """
            )
            st.latex(r"R_{daily} = \frac{Close_t}{Open_t} \times (1 - c)^2 - 1")
            st.latex(r"R_{cumulative} = \prod_{i=1}^{t} (1 + R_{daily,i})")
            st.markdown(
                """
                其中 $c$ 为手续费率，乘平方是因为买入和卖出各收一次
                """
            )

        with col2:
            st.markdown(
                f"""
                <div style="border-left:4px solid {STRATEGY_COLORS['隔夜交易']}; padding-left:12px;">
                <h4 style="color:{STRATEGY_COLORS['隔夜交易']};">🟢 隔夜交易策略</h4>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                **交易逻辑：**
                - 每日收盘买入，次日开盘卖出
                - 持仓跨越夜间时段

                **计算公式：**
                """
            )
            st.latex(r"R_{daily} = \frac{Open_{t+1}}{Close_t} \times (1 - c)^2 - 1")
            st.latex(r"R_{cumulative} = \prod_{i=1}^{t} (1 + R_{daily,i})")
            st.markdown(
                """
                利用收盘价到次日开盘价之间的隔夜收益
                """
            )

        with col3:
            st.markdown(
                f"""
                <div style="border-left:4px solid {STRATEGY_COLORS['长期持有']}; padding-left:12px;">
                <h4 style="color:{STRATEGY_COLORS['长期持有']};">🔵 长期持有策略</h4>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                """
                **交易逻辑：**
                - 期初买入，期末卖出
                - 期间不做任何交易

                **计算公式：**
                """
            )
            st.latex(r"R_{daily} = \frac{Close_t}{Close_{t-1}} - 1")
            st.latex(r"R_{cumulative} = \frac{Close_T}{Close_0} \times (1 - c)^2")
            st.markdown(
                """
                仅在期初和期末各收取一次手续费
                """
            )

        st.markdown("---")
        st.subheader("📊 回测指标公式")

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("**总收益率**")
            st.latex(r"R_{total} = CR_{final} - 1")
            st.markdown("**年化收益率**")
            st.latex(r"R_{annual} = (1 + R_{total})^{252/N} - 1")
        with m2:
            st.markdown("**最大回撤**")
            st.latex(r"MDD = \min_t\left(\frac{CR_t}{\max_{0 \leq s \leq t} CR_s} - 1\right)")
            st.markdown("**年化波动率**")
            st.latex(r"\sigma_{annual} = \sigma_{daily} \times \sqrt{252}")
        with m3:
            st.markdown("**胜率**")
            st.latex(r"WinRate = \frac{\text{盈利天数}}{\text{总交易日}}")
            st.markdown("**夏普比率**")
            st.latex(r"Sharpe = \frac{R_{annual} - R_f}{\sigma_{annual}}")

        st.caption("其中 $CR$ 为累计收益倍数，$N$ 为总交易日数，$R_f$ 为无风险利率")


def render_metrics_cards(metrics_df):
    formatted = format_metrics(metrics_df)
    strategies_list = metrics_df.index.tolist()

    cols = st.columns(len(strategies_list))
    for idx, strategy in enumerate(strategies_list):
        color = STRATEGY_COLORS.get(strategy, "#333")
        with cols[idx]:
            st.markdown(
                f"""
                <div style="background: linear-gradient(135deg, {color}22, {color}11); 
                            border: 2px solid {color}; border-radius: 12px; padding: 16px;">
                    <h3 style="color: {color}; margin: 0 0 8px 0;">{strategy}</h3>
                </div>
                """,
                unsafe_allow_html=True,
            )
            total_ret = formatted.loc[strategy, "总收益率"]
            ann_ret = formatted.loc[strategy, "年化收益率"]
            mdd = formatted.loc[strategy, "最大回撤"]
            sharpe = formatted.loc[strategy, "Sharpe Ratio"]
            win_rate = formatted.loc[strategy, "胜率"]
            vol = formatted.loc[strategy, "年化波动率"]

            c1, c2 = st.columns(2)
            c1.metric("📈 总收益率", total_ret)
            c2.metric("📅 年化收益", ann_ret)
            c1.metric("📉 最大回撤", mdd)
            c2.metric("⚡ Sharpe比率", sharpe)
            c1.metric("🎯 胜率", win_rate)
            c2.metric("📊 年化波动", vol)


def render_analysis_section(ticker_name, data, strategies, metrics_df):
    st.header("📊 回测分析结果")

    if data is None:
        return

    st.subheader("📋 数据概览")
    col_info1, col_info2, col_info3, col_info4 = st.columns(4)
    col_info1.metric("🏷️ 股票代码", ticker_name)
    col_info2.metric(
        "📅 数据区间",
        f"{data.index[0].strftime('%Y-%m-%d')} ~ {data.index[-1].strftime('%Y-%m-%d')}",
    )
    col_info3.metric("📏 交易日数", f"{len(data)} 天")
    col_info4.metric(
        "💰 价格区间",
        f"${data['Low'].min():.2f} ~ ${data['High'].max():.2f}",
    )

    st.markdown("---")
    st.subheader("🕯️ 价格走势")
    fig_candle = plot_price_candlestick_plotly(data, ticker_name)
    st.plotly_chart(fig_candle, use_container_width=True)

    with st.expander("📖 查看策略计算公式说明"):
        render_strategy_descriptions()

    st.markdown("---")
    st.subheader("🏆 策略指标对比")
    render_metrics_cards(metrics_df)

    st.markdown("")
    formatted_df = format_metrics(metrics_df)
    st.dataframe(
        formatted_df.style.background_gradient(cmap="RdYlGn", axis=0, subset=["总收益率", "年化收益率", "胜率", "Sharpe Ratio"])
        .background_gradient(cmap="RdYlGn_r", axis=0, subset=["最大回撤", "年化波动率"]),
        use_container_width=True,
    )

    st.markdown("---")
    st.subheader("📈 累计收益曲线")
    fig_cum = plot_cumulative_returns_plotly(strategies, ticker_name)
    st.plotly_chart(fig_cum, use_container_width=True)

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.subheader("📉 回撤分析")
        fig_dd = plot_drawdown_plotly(strategies, ticker_name)
        st.plotly_chart(fig_dd, use_container_width=True)

    with col_chart2:
        st.subheader("🎯 综合指标雷达图")
        fig_radar = plot_metrics_radar_plotly(metrics_df)
        st.plotly_chart(fig_radar, use_container_width=True)

    st.subheader("📊 日收益率时序图")
    fig_daily = plot_daily_returns_plotly(strategies, ticker_name)
    st.plotly_chart(fig_daily, use_container_width=True)

    st.subheader("📉 收益率分布直方图")
    fig_hist = plot_returns_distribution_plotly(strategies, ticker_name)
    st.plotly_chart(fig_hist, use_container_width=True)

    st.markdown("---")
    st.subheader("💾 导出数据")
    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        csv_metrics = metrics_df.to_csv(index=True, encoding="utf-8-sig")
        st.download_button(
            label="📥 下载回测指标 (CSV)",
            data=csv_metrics,
            file_name=f"{ticker_name}_metrics.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col_dl2:
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            metrics_df.to_excel(writer, sheet_name="回测指标")
            for s_name, s_df in strategies.items():
                safe_name = s_name.replace("/", "_")
                s_df.to_excel(writer, sheet_name=f"策略_{safe_name}")
            data.to_excel(writer, sheet_name="原始行情数据")

        excel_data = output.getvalue()
        st.download_button(
            label="📥 下载完整报告 (Excel)",
            data=excel_data,
            file_name=f"{ticker_name}_backtest_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )


def main():
    init_session_state()
    render_header()

    config = render_sidebar()
    run_clicked = config["run_button"]

    data = None
    ticker_name = config["ticker"]

    if run_clicked:
        with st.status("📊 正在执行回测分析...", expanded=True) as status:
            try:
                st.write("📡 获取行情数据...")
                if config["data_source"] == "🌐 在线股票数据":
                    ticker = config["selected_ticker"]
                    if config["period"]:
                        data = fetch_stock_data(ticker, period=config["period"])
                    else:
                        data = fetch_stock_data(
                            ticker,
                            start_date=config["start_date"],
                            end_date=config["end_date"],
                        )
                    ticker_name = ticker
                elif config["data_source"] == "📁 上传本地文件":
                    data = config["uploaded_data"]
                    if data is None:
                        status.update(label="❌ 请先上传数据文件", state="error", expanded=True)
                        st.error("未检测到有效上传数据，请先上传 CSV 或 Excel 文件")
                        return
                    if config["start_date"] or config["end_date"]:
                        data = filter_data_by_date(
                            data, config["start_date"], config["end_date"]
                        )
                elif config["data_source"] == "🎲 使用示例数据":
                    if config["period"]:
                        data = generate_sample_data(
                            ticker_name, period=config["period"]
                        )
                    else:
                        data = generate_sample_data(
                            ticker_name,
                            start_date=config["start_date"],
                            end_date=config["end_date"],
                        )

                if data is None or data.empty:
                    status.update(label="❌ 数据获取失败", state="error", expanded=True)
                    st.error("未能获取有效数据，请检查网络连接或数据文件")
                    return

                st.write(f"✅ 数据加载完成，共 {len(data)} 条记录")

                st.write("⚙️ 运行三种策略回测...")
                strategies, metrics_df = run_backtest(
                    data,
                    ticker_name,
                    config["commission_rate"],
                    config["risk_free_rate"],
                )
                st.write("✅ 策略回测完成")

                st.session_state.data = data
                st.session_state.ticker_name = ticker_name
                st.session_state.strategies = strategies
                st.session_state.metrics_df = metrics_df
                st.session_state.run_clicked = True

                status.update(label="✅ 回测分析完成！", state="complete", expanded=False)

            except Exception as e:
                status.update(label="❌ 回测过程出错", state="error", expanded=True)
                st.error(f"回测执行失败: {str(e)}")
                import traceback
                with st.expander("🔍 查看详细错误信息"):
                    st.code(traceback.format_exc())
                return

    if (
        st.session_state.run_clicked
        and st.session_state.data is not None
        and st.session_state.strategies is not None
    ):
        render_analysis_section(
            st.session_state.ticker_name,
            st.session_state.data,
            st.session_state.strategies,
            st.session_state.metrics_df,
        )
    else:
        st.info("👈 请在左侧配置面板设置参数后，点击 **'🚀 开始回测分析'** 按钮")

        st.markdown("---")
        st.markdown("### 📌 功能亮点")
        f1, f2, f3 = st.columns(3)
        with f1:
            st.markdown(
                """
                **🌐 多数据源**
                - ✅ Yahoo Finance 在线数据
                - ✅ 30+ 热门股票快速选择
                - ✅ 支持自定义股票代码
                - ✅ 本地上传 CSV/Excel
                - ✅ 示例数据快速体验
                """
            )
        with f2:
            st.markdown(
                """
                **📊 三种策略对比**
                - 🔴 日内交易 (开盘买，收盘卖)
                - 🟢 隔夜交易 (收盘买，次日开盘卖)
                - 🔵 长期持有 (Buy & Hold)
                - 可调节手续费率和无风险利率
                """
            )
        with f3:
            st.markdown(
                """
                **📈 丰富可视化**
                - 🕯️ 交互式 K 线图
                - 📈 累计收益对比曲线
                - 📉 回撤曲线分析
                - 🎯 综合指标雷达图
                - 📊 收益率分布直方图
                """
            )


if __name__ == "__main__":
    main()
