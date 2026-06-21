export interface DailyReturn {
  date: string;
  return: number;
  cumulative: number;
}

export interface Drawdown {
  date: string;
  drawdown: number;
}

export interface StockData {
  date: string;
  open?: number;
  high?: number;
  low?: number;
  close?: number;
  volume?: number;
}

export interface StrategyMetrics {
  totalReturn: number;
  annualizedReturn: number;
  maxDrawdown: number;
  winRate: number;
  annualizedVolatility: number;
  sharpeRatio: number;
}

export interface StrategyData {
  dailyReturns: DailyReturn[];
  drawdowns: Drawdown[];
  metrics: StrategyMetrics;
}

export interface BacktestResponse {
  ticker: string;
  dateRange: {
    start: string;
    end: string;
  };
  dataCount: number;
  strategies: Record<string, StrategyData>;
  stockData: StockData[];
}

export type TimeRange = 'all' | '24h' | '5d' | '1m';

export interface BacktestConfig {
  ticker: string;
  startDate?: string;
  endDate?: string;
  period: string;
  commissionRate: number;
  riskFreeRate: number;
  dataSource: 'online' | 'upload' | 'sample';
}

export interface StrategyFormula {
  name: string;
  description: string;
  formula: string;
  color?: string;
}

export interface MetricFormula {
  name: string;
  description: string;
  formula: string;
}

export interface FormulasResponse {
  strategies: StrategyFormula[];
  metrics: MetricFormula[];
}

export type ChartType = 'cumulative' | 'drawdown' | 'daily';

export const STRATEGY_COLORS: Record<string, string> = {
  '日内交易': '#FF6B6B',
  '隔夜交易': '#4ECDC4',
  '长期持有': '#45B7D1',
};

export const CHART_TYPES: { key: ChartType; label: string }[] = [
  { key: 'cumulative', label: '累计收益' },
  { key: 'drawdown', label: '回撤曲线' },
  { key: 'daily', label: '日收益率' },
];

export const TIME_RANGES: { key: TimeRange; label: string; days: number }[] = [
  { key: 'all', label: '全部', days: 0 },
  { key: '1m', label: '1个月', days: 30 },
  { key: '5d', label: '5天', days: 5 },
  { key: '24h', label: '24h', days: 1 },
];
