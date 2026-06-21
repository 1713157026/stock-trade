import { create } from 'zustand';
import type { BacktestConfig, BacktestResponse, ChartType } from '@/types';

interface BacktestState {
  config: BacktestConfig;
  result: BacktestResponse | null;
  loading: boolean;
  error: string | null;
  chartType: ChartType;
  setConfig: (config: Partial<BacktestConfig>) => void;
  setResult: (result: BacktestResponse | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setChartType: (type: ChartType) => void;
}

export const useBacktestStore = create<BacktestState>((set) => ({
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
  setConfig: (config) =>
    set((state) => ({
      config: { ...state.config, ...config },
    })),
  setResult: (result) => set({ result }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  setChartType: (chartType) => set({ chartType }),
}));
