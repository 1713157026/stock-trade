import { create } from 'zustand';
import type { BacktestConfig, BacktestResponse, ChartType, TimeRange } from '@/types';

interface BacktestState {
  config: BacktestConfig;
  result: BacktestResponse | null;
  loading: boolean;
  error: string | null;
  chartType: ChartType;
  timeRange: TimeRange;
  visibleStrategies: string[];
  setConfig: (config: Partial<BacktestConfig>) => void;
  setResult: (result: BacktestResponse | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setChartType: (type: ChartType) => void;
  setTimeRange: (range: TimeRange) => void;
  toggleStrategyVisibility: (strategyName: string) => void;
  setVisibleStrategies: (strategies: string[]) => void;
}

export const useBacktestStore = create<BacktestState>((set, get) => ({
  config: {
    ticker: 'AAPL',
    period: '3y',
    commissionRate: 0.001,
    riskFreeRate: 0.02,
    dataSource: 'sample',
  },
  result: null,
  loading: false,
  error: null,
  chartType: 'cumulative',
  timeRange: 'all',
  visibleStrategies: [],
  setConfig: (config) =>
    set((state) => ({
      config: { ...state.config, ...config },
    })),
  setResult: (result) => {
    const visibleStrategies = result ? Object.keys(result.strategies) : [];
    set({ result, visibleStrategies });
  },
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  setChartType: (chartType) => set({ chartType }),
  setTimeRange: (timeRange) => set({ timeRange }),
  toggleStrategyVisibility: (strategyName) => {
    const { visibleStrategies } = get();
    const newVisible = visibleStrategies.includes(strategyName)
      ? visibleStrategies.filter((s) => s !== strategyName)
      : [...visibleStrategies, strategyName];
    set({ visibleStrategies: newVisible });
  },
  setVisibleStrategies: (visibleStrategies) => set({ visibleStrategies }),
}));
