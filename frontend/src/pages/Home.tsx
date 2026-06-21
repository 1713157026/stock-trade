import { useEffect } from 'react';
import { TrendingUp, Zap, Target } from 'lucide-react';
import ControlPanel from '@/components/ControlPanel';
import StrategyChart from '@/components/StrategyChart';
import MetricsTable from '@/components/MetricsTable';
import FormulaGuide from '@/components/FormulaGuide';
import { useBacktestStore } from '@/store/useBacktestStore';
import { fetchBacktest } from '@/utils/api';

export default function Home() {
  const { config, setResult, setLoading, setError, loading, error } = useBacktestStore();

  useEffect(() => {
    const loadInitialData = async () => {
      if (config.dataSource === 'sample') {
        setLoading(true);
        try {
          const result = await fetchBacktest(config);
          setResult(result);
        } catch (err) {
          setError(err instanceof Error ? err.message : '加载失败');
        } finally {
          setLoading(false);
        }
      }
    };
    loadInitialData();
  }, []);

  return (
    <div className="min-h-screen">
      <header className="border-b border-white/10 backdrop-blur-xl bg-slate-900/50 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/30">
                <TrendingUp className="w-5 h-5 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">策略回测平台</h1>
                <p className="text-xs text-gray-400">股票交易策略可视化分析</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2 text-sm text-gray-400">
                <Zap className="w-4 h-4 text-yellow-500" />
                <span>3 种策略</span>
              </div>
              <div className="flex items-center gap-2 text-sm text-gray-400">
                <Target className="w-4 h-4 text-green-500" />
                <span>6 项指标</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {error && (
        <div className="max-w-7xl mx-auto px-6 mt-6">
          <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-4 text-red-400 text-sm">
            {error}
          </div>
        </div>
      )}

      {loading && (
        <div className="max-w-7xl mx-auto px-6 mt-6">
          <div className="bg-cyan-500/10 border border-cyan-500/30 rounded-xl p-4 text-cyan-400 text-sm flex items-center gap-2">
            <div className="animate-spin rounded-full h-4 w-4 border-2 border-cyan-500 border-t-transparent" />
            正在计算回测数据...
          </div>
        </div>
      )}

      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1 space-y-6">
            <ControlPanel />
            <FormulaGuide />
          </div>
          <div className="lg:col-span-2 space-y-6">
            <StrategyChart />
            <MetricsTable />
          </div>
        </div>
      </main>

      <footer className="border-t border-white/10 mt-12 py-6">
        <div className="max-w-7xl mx-auto px-6 text-center text-sm text-gray-500">
          <p>股票策略回测可视化平台 · 仅供学习与仅供学习交流，不构成投资建议</p>
        </div>
      </footer>
    </div>
  );
}
