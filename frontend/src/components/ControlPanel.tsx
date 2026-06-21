import { useState, useRef } from 'react';
import { Play, Upload, Settings, TrendingUp, Calendar, Building2 } from 'lucide-react';
import { useBacktestStore } from '@/store/useBacktestStore';
import { fetchBacktest, uploadCsv } from '@/utils/api';
import { cn } from '@/utils/cn';

const POPULAR_TICKERS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX'];
const PERIOD_OPTIONS = [
  { value: '1y', label: '1年' },
  { value: '3y', label: '3年' },
  { value: '5y', label: '5年' },
  { value: '10y', label: '10年' },
];

export default function ControlPanel() {
  const { config, setConfig, setResult, setLoading, setError } = useBacktestStore();
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleRunBacktest = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const result = await fetchBacktest(config);
      setResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : '回测失败');
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (file: File) => {
    if (!file.name.endsWith('.csv')) {
      setError('请上传 CSV 格式的文件');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const result = await uploadCsv(file, config.commissionRate, config.riskFreeRate);
      setResult(result);
      setConfig({ dataSource: 'upload' });
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) {
      handleFileUpload(file);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFileUpload(file);
    }
  };

  return (
    <div className="glass-card rounded-2xl p-6 space-y-6">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-cyan-400 flex items-center justify-center">
          <Settings className="w-5 h-5 text-white" />
        </div>
        <h2 className="text-xl font-bold text-white">回测参数设置</h2>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="space-y-2">
          <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
            <Building2 className="w-4 h-4" />
            股票代码
          </label>
          <input
            type="text"
            value={config.ticker}
            onChange={(e) => setConfig({ ticker: e.target.value.toUpperCase() })}
            className="w-full px-4 py-2.5 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all"
            placeholder="例如: AAPL"
          />
          <div className="flex flex-wrap gap-2">
            {POPULAR_TICKERS.map((ticker) => (
              <button
                key={ticker}
                onClick={() => setConfig({ ticker, dataSource: 'online' })}
                className={cn(
                  'px-2.5 py-1 text-xs rounded-lg transition-all',
                  config.ticker === ticker && config.dataSource !== 'upload'
                    ? 'bg-cyan-500/20 text-cyan-400 border border-cyan-500/30'
                    : 'bg-white/5 text-gray-400 border border-white/10 hover:bg-white/10 hover:text-gray-300'
                )}
              >
                {ticker}
              </button>
            ))}
          </div>
        </div>

        <div className="space-y-2">
          <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
            <TrendingUp className="w-4 h-4" />
            时间周期
          </label>
          <div className="grid grid-cols-4 gap-2">
            {PERIOD_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                onClick={() => setConfig({ period: opt.value })}
                className={cn(
                  'py-2 rounded-xl text-sm font-medium transition-all',
                  config.period === opt.value
                    ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg shadow-cyan-500/20'
                    : 'bg-white/5 text-gray-400 hover:bg-white/10 hover:text-gray-300 border border-white/10'
                )}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <div className="space-y-2">
          <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
            <Calendar className="w-4 h-4" />
            开始日期
          </label>
          <input
            type="date"
            value={config.startDate || ''}
            onChange={(e) => setConfig({ startDate: e.target.value })}
            className="w-full px-4 py-2.5 bg-white/5 border border-white/10 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all"
          />
        </div>

        <div className="space-y-2">
          <label className="flex items-center gap-2 text-sm font-medium text-gray-300">
            <Calendar className="w-4 h-4" />
            结束日期
          </label>
          <input
            type="date"
            value={config.endDate || ''}
            onChange={(e) => setConfig({ endDate: e.target.value })}
            className="w-full px-4 py-2.5 bg-white/5 border border-white/10 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all"
          />
        </div>

        <div className="space-y-2">
          <label className="text-sm font-medium text-gray-300">
            手续费率: {(config.commissionRate * 100).toFixed(2)}%
          </label>
          <input
            type="range"
            min="0"
            max="0.01"
            step="0.0001"
            value={config.commissionRate}
            onChange={(e) => setConfig({ commissionRate: parseFloat(e.target.value) })}
            className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-cyan-500"
          />
          <div className="flex justify-between text-xs text-gray-500">
            <span>0%</span>
            <span>0.5%</span>
            <span>1%</span>
          </div>
        </div>

        <div className="space-y-2">
          <label className="text-sm font-medium text-gray-300">
            无风险利率: {(config.riskFreeRate * 100).toFixed(1)}%
          </label>
          <input
            type="range"
            min="0"
            max="0.1"
            step="0.005"
            value={config.riskFreeRate}
            onChange={(e) => setConfig({ riskFreeRate: parseFloat(e.target.value) })}
            className="w-full h-2 bg-white/10 rounded-lg appearance-none cursor-pointer accent-cyan-500"
          />
          <div className="flex justify-between text-xs text-gray-500">
            <span>0%</span>
            <span>5%</span>
            <span>10%</span>
          </div>
        </div>
      </div>

      <div className="space-y-2">
        <label className="text-sm font-medium text-gray-300">数据源</label>
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => setConfig({ dataSource: 'online' })}
            className={cn(
              'py-2.5 rounded-xl text-sm font-medium transition-all',
              config.dataSource === 'online'
                ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white'
                : 'bg-white/5 text-gray-400 hover:bg-white/10 border border-white/10'
            )}
          >
            在线获取
          </button>
          <button
            onClick={() => setConfig({ dataSource: 'sample' })}
            className={cn(
              'py-2.5 rounded-xl text-sm font-medium transition-all',
              config.dataSource === 'sample'
                ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white'
                : 'bg-white/5 text-gray-400 hover:bg-white/10 border border-white/10'
            )}
          >
            示例数据
          </button>
        </div>
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={cn(
          'border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-all',
          isDragging
            ? 'border-cyan-500 bg-cyan-500/10'
            : 'border-white/20 hover:border-white/30 hover:bg-white/5'
        )}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv"
          onChange={handleFileChange}
          className="hidden"
        />
        <Upload className="w-8 h-8 mx-auto mb-2 text-gray-400" />
        <p className="text-sm text-gray-400">点击或拖拽上传 CSV 文件</p>
        <p className="text-xs text-gray-500 mt-1">需包含 Date, Open, High, Low, Close, Volume 列</p>
      </div>

      <button
        onClick={handleRunBacktest}
        disabled={config.dataSource === 'upload'}
        className="w-full py-3.5 rounded-xl font-semibold text-white bg-gradient-to-r from-cyan-500 to-blue-500 hover:from-cyan-400 hover:to-blue-400 shadow-lg shadow-cyan-500/25 hover:shadow-cyan-500/40 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
      >
        <Play className="w-5 h-5" />
        开始回测
      </button>
    </div>
  );
}
