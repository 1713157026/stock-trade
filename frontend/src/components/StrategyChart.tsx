import { useMemo } from 'react';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import { useBacktestStore } from '@/store/useBacktestStore';
import { STRATEGY_COLORS, CHART_TYPES, TIME_RANGES, type TimeRange, type StockData } from '@/types';
import { cn } from '@/utils/cn';
import { TrendingUp, TrendingDown, BarChart3, Clock, Calendar, ArrowUpRight, ArrowDownRight } from 'lucide-react';

function getFilteredDataByTimeRange<T extends { date: string }>(data: T[], timeRange: TimeRange): T[] {
  if (timeRange === 'all' || data.length === 0) {
    return data;
  }

  const rangeConfig = TIME_RANGES.find((r) => r.key === timeRange);
  if (!rangeConfig || rangeConfig.days === 0) {
    return data;
  }

  const days = rangeConfig.days;
  const startIndex = Math.max(0, data.length - days);
  return data.slice(startIndex);
}

function calculateStockStats(stockData: StockData[]) {
  if (stockData.length === 0) {
    return null;
  }

  const closes = stockData.map((d) => d.close).filter((v): v is number => v !== undefined);
  const highs = stockData.map((d) => d.high).filter((v): v is number => v !== undefined);
  const lows = stockData.map((d) => d.low).filter((v): v is number => v !== undefined);
  const opens = stockData.map((d) => d.open).filter((v): v is number => v !== undefined);

  if (closes.length === 0) {
    return null;
  }

  const highestHigh = highs.length > 0 ? Math.max(...highs) : 0;
  const lowestLow = lows.length > 0 ? Math.min(...lows) : 0;
  const firstClose = closes[0];
  const lastClose = closes[closes.length - 1];
  const avgClose = closes.reduce((a, b) => a + b, 0) / closes.length;
  const priceChange = lastClose - firstClose;
  const priceChangePercent = ((lastClose - firstClose) / firstClose) * 100;

  const highestHighDate = stockData.find((d) => d.high === highestHigh)?.date;
  const lowestLowDate = stockData.find((d) => d.low === lowestLow)?.date;

  return {
    highestHigh,
    highestHighDate,
    lowestLow,
    lowestLowDate,
    firstClose,
    lastClose,
    avgClose,
    priceChange,
    priceChangePercent,
  };
}

export default function StrategyChart() {
  const { result, chartType, setChartType, timeRange, setTimeRange, visibleStrategies, toggleStrategyVisibility } = useBacktestStore();

  const { filteredStockData, filteredStrategies, stockStats } = useMemo(() => {
    if (!result) {
      return { filteredStockData: [], filteredStrategies: {}, stockStats: null };
    }

    const filteredStock = getFilteredDataByTimeRange(result.stockData, timeRange);
    
    const filteredStrat: typeof result.strategies = {};
    Object.keys(result.strategies).forEach((name) => {
      const strategy = result.strategies[name];
      filteredStrat[name] = {
        ...strategy,
        dailyReturns: getFilteredDataByTimeRange(strategy.dailyReturns, timeRange),
        drawdowns: getFilteredDataByTimeRange(strategy.drawdowns, timeRange),
      };
    });

    const stats = calculateStockStats(filteredStock);

    return { filteredStockData: filteredStock, filteredStrategies: filteredStrat, stockStats: stats };
  }, [result, timeRange]);

  const option = useMemo<EChartsOption>(() => {
    if (!result || !filteredStockData.length) {
      return {};
    }

    const strategyNames = Object.keys(filteredStrategies).filter((name) => visibleStrategies.includes(name));
    if (strategyNames.length === 0) {
      return {};
    }

    const firstStrategy = filteredStrategies[strategyNames[0]];
    const dates = firstStrategy?.dailyReturns.map((d) => d.date) || [];
    const stockDataMap = new Map(filteredStockData.map((d) => [d.date, d]));

    const tooltip = {
      trigger: 'axis' as const,
      backgroundColor: 'rgba(15, 23, 42, 0.98)',
      borderColor: 'rgba(255, 255, 255, 0.15)',
      borderWidth: 1,
      padding: [12, 16],
      textStyle: {
        color: '#e2e8f0',
        fontSize: 12,
      },
      axisPointer: {
        type: 'cross' as const,
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.3)',
          width: 1,
        },
        label: {
          backgroundColor: 'rgba(15, 23, 42, 0.9)',
          color: '#e2e8f0',
          fontSize: 11,
        },
      },
    };

    const grid = {
      left: '3%',
      right: '4%',
      bottom: '12%',
      top: '18%',
      containLabel: true,
    };

    const dataZoom = [
      {
        type: 'inside' as const,
        xAxisIndex: [0],
        start: 0,
        end: 100,
        zoomOnMouseWheel: true,
        moveOnMouseMove: true,
        moveOnMouseWheel: false,
      },
      {
        type: 'slider' as const,
        xAxisIndex: [0],
        start: 0,
        end: 100,
        height: 20,
        bottom: 5,
        borderColor: 'rgba(255, 255, 255, 0.1)',
        backgroundColor: 'rgba(255, 255, 255, 0.05)',
        fillerColor: 'rgba(56, 189, 248, 0.2)',
        handleStyle: {
          color: '#38bdf8',
          borderColor: '#38bdf8',
        },
        textStyle: {
          color: '#94a3b8',
          fontSize: 10,
        },
        dataBackground: {
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.3)',
          },
          areaStyle: {
            color: 'rgba(255, 255, 255, 0.1)',
          },
        },
        selectedDataBackground: {
          lineStyle: {
            color: '#38bdf8',
          },
          areaStyle: {
            color: 'rgba(56, 189, 248, 0.3)',
          },
        },
      },
    ];

    const toolbox = {
      feature: {
        dataZoom: {
          yAxisIndex: false,
          title: {
            zoom: '区域缩放',
            back: '重置缩放',
          },
        },
        restore: {
          title: '还原',
        },
        saveAsImage: {
          title: '保存图片',
        },
      },
      top: 0,
      right: 0,
      iconStyle: {
        borderColor: '#94a3b8',
      },
    } as const;

    const xAxis = {
      type: 'category' as const,
      data: dates,
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)',
        },
      },
      axisLabel: {
        color: '#94a3b8',
        fontSize: 11,
        rotate: dates.length > 30 ? 45 : 0,
      },
      splitLine: {
        show: false,
      },
    };

    const legend = {
      data: strategyNames,
      top: 0,
      left: 'center',
      textStyle: {
        color: '#94a3b8',
        fontSize: 12,
      },
      itemWidth: 20,
      itemHeight: 10,
      itemGap: 20,
      selected: Object.fromEntries(strategyNames.map((name) => [name, visibleStrategies.includes(name)])),
    };

    if (chartType === 'cumulative') {
      const series = strategyNames.map((name) => ({
        name,
        type: 'line' as const,
        smooth: true,
        symbol: 'emptyCircle',
        symbolSize: 6,
        showSymbol: false,
        lineStyle: {
          width: 2.5,
          color: STRATEGY_COLORS[name] || '#45B7D1',
        },
        areaStyle: {
          color: {
            type: 'linear' as const,
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: (STRATEGY_COLORS[name] || '#45B7D1') + '30',
              },
              {
                offset: 1,
                color: (STRATEGY_COLORS[name] || '#45B7D1') + '00',
              },
            ],
          },
        },
        data: filteredStrategies[name].dailyReturns.map((d) => d.cumulative.toFixed(4)),
        emphasis: {
          focus: 'series' as const,
          itemStyle: {
            borderWidth: 2,
          },
        },
      }));

      return {
        tooltip: {
          ...tooltip,
          formatter: (params: any) => {
            const date = params[0]?.axisValue || '';
            const stockData = stockDataMap.get(date);
            let html = `<div class="font-bold mb-2 text-sm border-b border-white/10 pb-2">${date}</div>`;

            if (stockData) {
              html += `<div class="mb-3 p-2 bg-white/5 rounded-lg">
                <div class="text-xs text-gray-400 mb-1.5 font-medium">股票行情</div>
                <div class="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
                  <div class="flex justify-between">
                    <span class="text-gray-400">开盘</span>
                    <span class="text-white font-mono">${stockData.open?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">收盘</span>
                    <span class="text-white font-mono">${stockData.close?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最高</span>
                    <span class="text-green-400 font-mono">${stockData.high?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最低</span>
                    <span class="text-red-400 font-mono">${stockData.low?.toFixed(2) || '-'}</span>
                  </div>
                </div>
              </div>`;
            }

            html += `<div class="text-xs text-gray-400 mb-1.5 font-medium">策略收益</div>`;
            params.forEach((item: any) => {
              const value = parseFloat(item.value);
              const color = item.color;
              html += `<div style="display:flex;justify-content:space-between;gap:20px;align-items:center;margin:4px 0;">
                <span style="display:flex;align-items:center;gap:6px;">
                  <span style="width:8px;height:8px;border-radius:50%;background:${color};"></span>
                  ${item.seriesName}
                </span>
                <span style="font-weight:600;color:${value >= 1 ? '#4ade80' : '#f87171'};">${((value - 1) * 100).toFixed(2)}%</span>
              </div>`;
            });
            return html;
          },
        },
        legend,
        grid,
        xAxis,
        dataZoom,
        toolbox,
        yAxis: {
          type: 'value' as const,
          axisLine: {
            show: false,
          },
          axisLabel: {
            color: '#94a3b8',
            fontSize: 11,
            formatter: (value: number) => value.toFixed(2),
          },
          splitLine: {
            lineStyle: {
              color: 'rgba(255, 255, 255, 0.06)',
            },
          },
        },
        series,
      };
    }

    if (chartType === 'drawdown') {
      const series = strategyNames.map((name) => ({
        name,
        type: 'line' as const,
        smooth: true,
        symbol: 'emptyCircle',
        symbolSize: 6,
        showSymbol: false,
        lineStyle: {
          width: 2,
          color: STRATEGY_COLORS[name] || '#45B7D1',
        },
        areaStyle: {
          color: {
            type: 'linear' as const,
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: (STRATEGY_COLORS[name] || '#45B7D1') + '20',
              },
              {
                offset: 1,
                color: (STRATEGY_COLORS[name] || '#45B7D1') + '00',
              },
            ],
          },
        },
        data: filteredStrategies[name].drawdowns.map((d) => d.drawdown.toFixed(6)),
        emphasis: {
          focus: 'series' as const,
        },
      }));

      return {
        tooltip: {
          ...tooltip,
          formatter: (params: any) => {
            const date = params[0]?.axisValue || '';
            const stockData = stockDataMap.get(date);
            let html = `<div class="font-bold mb-2 text-sm border-b border-white/10 pb-2">${date}</div>`;

            if (stockData) {
              html += `<div class="mb-3 p-2 bg-white/5 rounded-lg">
                <div class="text-xs text-gray-400 mb-1.5 font-medium">股票行情</div>
                <div class="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
                  <div class="flex justify-between">
                    <span class="text-gray-400">开盘</span>
                    <span class="text-white font-mono">${stockData.open?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">收盘</span>
                    <span class="text-white font-mono">${stockData.close?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最高</span>
                    <span class="text-green-400 font-mono">${stockData.high?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最低</span>
                    <span class="text-red-400 font-mono">${stockData.low?.toFixed(2) || '-'}</span>
                  </div>
                </div>
              </div>`;
            }

            html += `<div class="text-xs text-gray-400 mb-1.5 font-medium">策略回撤</div>`;
            params.forEach((item: any) => {
              const value = parseFloat(item.value);
              const color = item.color;
              html += `<div style="display:flex;justify-content:space-between;gap:20px;align-items:center;margin:4px 0;">
                <span style="display:flex;align-items:center;gap:6px;">
                  <span style="width:8px;height:8px;border-radius:50%;background:${color};"></span>
                  ${item.seriesName}
                </span>
                <span style="font-weight:600;color:#f87171;">${(value * 100).toFixed(2)}%</span>
              </div>`;
            });
            return html;
          },
        },
        legend,
        grid,
        xAxis,
        dataZoom,
        toolbox,
        yAxis: {
          type: 'value' as const,
          axisLine: {
            show: false,
          },
          axisLabel: {
            color: '#94a3b8',
            fontSize: 11,
            formatter: (value: number) => (value * 100).toFixed(0) + '%',
          },
          splitLine: {
            lineStyle: {
              color: 'rgba(255, 255, 255, 0.06)',
            },
          },
        },
        series,
      };
    }

    if (chartType === 'daily') {
      const series = strategyNames.map((name, index) => ({
        name,
        type: 'bar' as const,
        barWidth: '60%',
        itemStyle: {
          color: (params: any) => {
            const value = params.value;
            if (value >= 0) {
              return (STRATEGY_COLORS[name] || '#45B7D1') + 'cc';
            }
            return '#f87171cc';
          },
          borderRadius: [3, 3, 0, 0],
        },
        data: filteredStrategies[name].dailyReturns.map((d) => d.return.toFixed(6)),
        xAxisIndex: index,
        yAxisIndex: index,
      }));

      const yAxes = strategyNames.map(() => ({
        type: 'value' as const,
        axisLine: {
          show: false,
        },
        axisLabel: {
          color: '#94a3b8',
          fontSize: 10,
          formatter: (value: number) => (value * 100).toFixed(1) + '%',
        },
        splitLine: {
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.06)',
          },
        },
      }));

      const xAxes = strategyNames.map(() => ({
        type: 'category' as const,
        data: dates,
        axisLine: {
          lineStyle: {
            color: 'rgba(255, 255, 255, 0.2)',
          },
        },
        axisLabel: {
          show: false,
        },
        splitLine: {
          show: false,
        },
      }));

      const gridConfigs = strategyNames.map((_, i) => {
        const top = (i * 100) / strategyNames.length + 5;
        const height = 100 / strategyNames.length - 8;
        return {
          left: '3%',
          right: '4%',
          top: top + '%',
          height: height + '%',
        };
      });

      return {
        tooltip: {
          ...tooltip,
          formatter: (params: any) => {
            const date = params[0]?.axisValue || '';
            const stockData = stockDataMap.get(date);
            let html = `<div class="font-bold mb-2 text-sm border-b border-white/10 pb-2">${date}</div>`;

            if (stockData) {
              html += `<div class="mb-3 p-2 bg-white/5 rounded-lg">
                <div class="text-xs text-gray-400 mb-1.5 font-medium">股票行情</div>
                <div class="grid grid-cols-2 gap-x-4 gap-y-1 text-xs">
                  <div class="flex justify-between">
                    <span class="text-gray-400">开盘</span>
                    <span class="text-white font-mono">${stockData.open?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">收盘</span>
                    <span class="text-white font-mono">${stockData.close?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最高</span>
                    <span class="text-green-400 font-mono">${stockData.high?.toFixed(2) || '-'}</span>
                  </div>
                  <div class="flex justify-between">
                    <span class="text-gray-400">最低</span>
                    <span class="text-red-400 font-mono">${stockData.low?.toFixed(2) || '-'}</span>
                  </div>
                </div>
              </div>`;
            }

            params.forEach((item: any) => {
              const value = parseFloat(item.value || 0);
              const color = value >= 0 ? '#4ade80' : '#f87171';
              html += `<div style="display:flex;justify-content:space-between;gap:20px;align-items:center;margin:4px 0;">
                <span style="display:flex;align-items:center;gap:6px;">
                  <span style="width:8px;height:8px;border-radius:50%;background:${item.color};"></span>
                  ${item.seriesName}
                </span>
                <span style="font-weight:600;color:${color};">${(value * 100).toFixed(2)}%</span>
              </div>`;
            });
            return html;
          },
        },
        legend,
        grid: gridConfigs,
        xAxis: xAxes,
        yAxis: yAxes,
        dataZoom,
        toolbox,
        series: series.map((s, i) => ({
          ...s,
          xAxisIndex: i,
          yAxisIndex: i,
        })),
      };
    }

    return {};
  }, [result, chartType, filteredStockData, filteredStrategies, visibleStrategies]);

  if (!result) {
    return (
      <div className="glass-card rounded-2xl p-6 h-96 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 rounded-full bg-white/5 flex items-center justify-center">
            <svg className="w-8 h-8 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
            </svg>
          </div>
          <p className="text-gray-400 text-sm">点击开始回测查看策略图表</p>
        </div>
      </div>
    );
  }

  const allStrategyNames = Object.keys(result.strategies);

  return (
    <div className="glass-card rounded-2xl p-6">
      <div className="flex flex-col gap-4 mb-4">
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div>
            <h2 className="text-xl font-bold text-white">策略分析图表</h2>
            <p className="text-sm text-gray-400 mt-0.5">
              {result.ticker} · {result.dateRange.start} ~ {result.dateRange.end} · {result.dataCount} 个交易日
            </p>
          </div>
          <div className="flex gap-1 bg-white/5 rounded-xl p-1">
            {CHART_TYPES.map((type) => (
              <button
                key={type.key}
                onClick={() => setChartType(type.key)}
                className={cn(
                  'px-4 py-1.5 rounded-lg text-sm font-medium transition-all',
                  chartType === type.key
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-md'
                    : 'text-gray-400 hover:text-white'
                )}
              >
                {type.label}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center justify-between flex-wrap gap-3">
          <div className="flex gap-1 bg-white/5 rounded-xl p-1">
            {TIME_RANGES.map((range) => (
              <button
                key={range.key}
                onClick={() => setTimeRange(range.key)}
                className={cn(
                  'px-3 py-1.5 rounded-lg text-sm font-medium transition-all flex items-center gap-1.5',
                  timeRange === range.key
                    ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-md'
                    : 'text-gray-400 hover:text-white'
                )}
              >
                {range.key === '24h' && <Clock className="w-3.5 h-3.5" />}
                {(range.key === '5d' || range.key === '1m') && <Calendar className="w-3.5 h-3.5" />}
                {range.key === 'all' && <BarChart3 className="w-3.5 h-3.5" />}
                {range.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-sm text-gray-400">曲线显示:</span>
            {allStrategyNames.map((name) => (
              <label
                key={name}
                className={cn(
                  'flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm cursor-pointer transition-all',
                  visibleStrategies.includes(name)
                    ? 'bg-white/10 text-white'
                    : 'bg-white/5 text-gray-500 hover:bg-white/10'
                )}
              >
                <input
                  type="checkbox"
                  checked={visibleStrategies.includes(name)}
                  onChange={() => toggleStrategyVisibility(name)}
                  className="w-3.5 h-3.5 rounded border-gray-600 bg-white/10 text-cyan-500 focus:ring-cyan-500 focus:ring-offset-0"
                />
                <span
                  className="w-2.5 h-2.5 rounded-full"
                  style={{ backgroundColor: STRATEGY_COLORS[name] || '#45B7D1' }}
                />
                {name}
              </label>
            ))}
          </div>
        </div>
      </div>

      <div className="h-96">
        <ReactECharts
          option={option}
          style={{ height: '100%', width: '100%' }}
          theme="dark"
          notMerge={true}
          opts={{ renderer: 'canvas' }}
        />
      </div>

      {stockStats && (
        <div className="mt-6 pt-6 border-t border-white/10">
          <h3 className="text-sm font-semibold text-white mb-4 flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-cyan-400" />
            当前时间范围统计
            <span className="text-xs text-gray-500 font-normal">
              ({filteredStockData.length} 条数据)
            </span>
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <ArrowUpRight className="w-3.5 h-3.5 text-green-400" />
                最高价
              </div>
              <div className="text-xl font-bold text-green-400 font-mono">
                ${stockStats.highestHigh.toFixed(2)}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                {stockStats.highestHighDate}
              </div>
            </div>

            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <ArrowDownRight className="w-3.5 h-3.5 text-red-400" />
                最低价
              </div>
              <div className="text-xl font-bold text-red-400 font-mono">
                ${stockStats.lowestLow.toFixed(2)}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                {stockStats.lowestLowDate}
              </div>
            </div>

            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
                收盘价
              </div>
              <div className="text-xl font-bold text-white font-mono">
                ${stockStats.lastClose.toFixed(2)}
              </div>
              <div className={cn(
                'text-xs mt-1 flex items-center gap-1',
                stockStats.priceChange >= 0 ? 'text-green-400' : 'text-red-400'
              )}>
                {stockStats.priceChange >= 0 ? '+' : ''}{stockStats.priceChange.toFixed(2)}
                ({stockStats.priceChangePercent >= 0 ? '+' : ''}{stockStats.priceChangePercent.toFixed(2)}%)
              </div>
            </div>

            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <BarChart3 className="w-3.5 h-3.5 text-purple-400" />
                平均价
              </div>
              <div className="text-xl font-bold text-purple-400 font-mono">
                ${stockStats.avgClose.toFixed(2)}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                期间平均
              </div>
            </div>

            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-yellow-400" />
                开盘价
              </div>
              <div className="text-xl font-bold text-yellow-400 font-mono">
                ${stockStats.firstClose.toFixed(2)}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                期初价格
              </div>
            </div>

            <div className="bg-white/5 rounded-xl p-4 border border-white/5">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1.5">
                <TrendingDown className="w-3.5 h-3.5 text-orange-400" />
                价格振幅
              </div>
              <div className="text-xl font-bold text-orange-400 font-mono">
                {(((stockStats.highestHigh - stockStats.lowestLow) / stockStats.lowestLow) * 100).toFixed(2)}%
              </div>
              <div className="text-xs text-gray-500 mt-1">
                ${(stockStats.highestHigh - stockStats.lowestLow).toFixed(2)}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
