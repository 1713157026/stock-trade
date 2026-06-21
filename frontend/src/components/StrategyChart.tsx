import { useMemo } from 'react';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import { useBacktestStore } from '@/store/useBacktestStore';
import { STRATEGY_COLORS, CHART_TYPES } from '@/types';
import { cn } from '@/utils/cn';

export default function StrategyChart() {
  const { result, chartType, setChartType } = useBacktestStore();

  const option = useMemo<EChartsOption>(() => {
    if (!result) {
      return {};
    }

    const strategyNames = Object.keys(result.strategies);
    const firstStrategy = result.strategies[strategyNames[0]];
    const dates = firstStrategy?.dailyReturns.map((d) => d.date) || [];

    const tooltip = {
      trigger: 'axis' as const,
      backgroundColor: 'rgba(15, 23, 42, 0.95)',
      borderColor: 'rgba(255, 255, 255, 0.1)',
      textStyle: {
        color: '#e2e8f0',
        fontSize: 12,
      },
      axisPointer: {
        type: 'cross' as const,
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)',
        },
      },
    };

    const grid = {
      left: '3%',
      right: '4%',
      bottom: '3%',
      top: '15%',
      containLabel: true,
    };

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
      },
      splitLine: {
        show: false,
      },
    };

    const legend = {
      data: strategyNames,
      top: 0,
      textStyle: {
        color: '#94a3b8',
        fontSize: 12,
      },
      itemWidth: 20,
      itemHeight: 10,
      itemGap: 20,
    };

    if (chartType === 'cumulative') {
      const series = strategyNames.map((name) => ({
        name,
        type: 'line' as const,
        smooth: true,
        symbol: 'none',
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
        data: result.strategies[name].dailyReturns.map((d) => d.cumulative.toFixed(4)),
      }));

      return {
        tooltip: {
          ...tooltip,
          formatter: (params: any) => {
            const date = params[0]?.axisValue || '';
            let html = `<div class="font-medium mb-1">${date}</div>`;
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
        symbol: 'none',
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
        data: result.strategies[name].drawdowns.map((d) => d.drawdown.toFixed(6)),
      }));

      return {
        tooltip: {
          ...tooltip,
          formatter: (params: any) => {
            const date = params[0]?.axisValue || '';
            let html = `<div class="font-medium mb-1">${date}</div>`;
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
        data: result.strategies[name].dailyReturns.map((d) => d.return.toFixed(6)),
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
            const value = parseFloat(params[0]?.value || 0);
            return `<div class="font-medium mb-1">${date}</div>
              <div style="display:flex;justify-content:space-between;gap:20px;align-items:center;">
                <span>${params[0]?.seriesName}</span>
                <span style="font-weight:600;color:${value >= 0 ? '#4ade80' : '#f87171'};">${(value * 100).toFixed(2)}%</span>
              </div>`;
          },
        },
        legend,
        grid: gridConfigs,
        xAxis: xAxes,
        yAxis: yAxes,
        series: series.map((s, i) => ({
          ...s,
          xAxisIndex: i,
          yAxisIndex: i,
        })),
      };
    }

    return {};
  }, [result, chartType]);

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

  return (
    <div className="glass-card rounded-2xl p-6">
      <div className="flex items-center justify-between mb-4">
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
      <div className="h-96">
        <ReactECharts
          option={option}
          style={{ height: '100%', width: '100%' }}
          theme="dark"
          notMerge={true}
        />
      </div>
    </div>
  );
}
