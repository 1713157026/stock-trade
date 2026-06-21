import type { BacktestConfig, BacktestResponse, FormulasResponse } from '@/types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

export async function fetchBacktest(config: BacktestConfig): Promise<BacktestResponse> {
  const response = await fetch(`${API_BASE_URL}/api/backtest`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      ticker: config.ticker,
      startDate: config.startDate,
      endDate: config.endDate,
      period: config.period,
      commissionRate: config.commissionRate,
      riskFreeRate: config.riskFreeRate,
      useSample: config.dataSource === 'sample',
    }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: '请求失败' }));
    throw new Error(error.error || `HTTP ${response.status}`);
  }

  return response.json();
}

export async function uploadCsv(
  file: File,
  commissionRate: number,
  riskFreeRate: number
): Promise<BacktestResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('commissionRate', String(commissionRate));
  formData.append('riskFreeRate', String(riskFreeRate));

  const response = await fetch(`${API_BASE_URL}/api/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ error: '上传失败' }));
    throw new Error(error.error || `HTTP ${response.status}`);
  }

  return response.json();
}

export async function fetchFormulas(): Promise<FormulasResponse> {
  const response = await fetch(`${API_BASE_URL}/api/formulas`);

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }

  return response.json();
}
