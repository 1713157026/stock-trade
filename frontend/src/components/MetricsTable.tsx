import { useBacktestStore } from '@/store/useBacktestStore';
import { STRATEGY_COLORS } from '@/types';
import { TrendingUp, TrendingDown, BarChart3, Target, Activity, Gauge } from 'lucide-react';

const METRIC_INFO = [
  { key: 'totalReturn', label: '总收益率', icon: TrendingUp, format: (v: number) => `${(v * 100).toFixed(2)}%` },
  { key: 'annualizedReturn', label: '年化收益率', icon: BarChart3, format: (v: number) => `${(v * 100).toFixed(2)}%` },
  { key: 'maxDrawdown', label: '最大回撤', icon: TrendingDown, format: (v: number) => `${(v * 100).toFixed(2)}%` },
  { key: 'winRate', label: '胜率', icon: Target, format: (v: number) => `${(v * 100).toFixed(2)}%` },
  { key: 'annualizedVolatility', label: '年化波动率', icon: Activity, format: (v: number) => `${(v * 100).toFixed(2)}%` },
  { key: 'sharpeRatio', label: 'Sharpe Ratio', icon: Gauge, format: (v: number) => v.toFixed(2) },
];

export default function MetricsTable() {
  const { result } = useBacktestStore();

  if (!result) {
    return null;
  }

  const strategyNames = Object.keys(result.strategies);

  return (
    <div className="glass-card rounded-2xl p-6">
      <h2 className="text-xl font-bold text-white mb-5">回测指标对比</h2>
      
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-white/10">
              <th className="text-left py-3 px-4 text-sm font-medium text-gray-400">指标</th>
              {strategyNames.map((name) => (
                <th key={name} className="text-right py-3 px-4">
                  <div className="flex items-center justify-end gap-2">
                    <span
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: STRATEGY_COLORS[name] || '#45B7D1' }}
                    />
                    <span className="text-sm font-medium text-white">{name}</span>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {METRIC_INFO.map((metric) => {
              const Icon = metric.icon;
              const values = strategyNames.map(
                (name) => result.strategies[name]?.metrics?.[metric.key as keyof typeof result.strategies[string]['metrics']] ?? 0
              );
              const maxValue = Math.max(...values);
              const minValue = Math.min(...values);

              return (
                <tr key={metric.key} className="border-b border-white/5 hover:bg-white/5 transition-colors">
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2">
                      <Icon className="w-4 h-4 text-gray-500" />
                      <span className="text-sm text-gray-300">{metric.label}</span>
                    </div>
                  </td>
                  {strategyNames.map((name, idx) => {
                    const value = values[idx];
                    const isBest = metric.key === 'maxDrawdown' || metric.key === 'annualizedVolatility'
                      ? value === minValue
                      : value === maxValue;

                    return (
                      <td key={name} className="text-right py-3 px-4">
                        <span
                          className={`text-sm font-semibold font-mono ${
                            isBest ? 'text-cyan-400' : 'text-gray-200'
                          }`}
                        >
                          {metric.format(value)}
                        </span>
                        {isBest && (
                          <span className="ml-1.5 text-xs text-cyan-500">最优</span>
                        )}
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
