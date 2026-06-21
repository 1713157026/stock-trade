export interface DailyReturn {
  date: string;
  return: number;
  cumulative: number;
}

export interface Drawdown {
  date: string;
  drawdown: number;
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
}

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
