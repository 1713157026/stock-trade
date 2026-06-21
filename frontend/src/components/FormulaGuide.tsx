import { useState, useEffect } from 'react';
import { ChevronDown, ChevronUp, BookOpen, Calculator } from 'lucide-react';
import { fetchFormulas } from '@/utils/api';
import type { StrategyFormula, MetricFormula } from '@/types';

export default function FormulaGuide() {
  const [isOpen, setIsOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<'strategies' | 'metrics'>('strategies');
  const [strategies, setStrategies] = useState<StrategyFormula[]>([]);
  const [metrics, setMetrics] = useState<MetricFormula[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen && strategies.length === 0) {
      loadFormulas();
    }
  }, [isOpen]);

  const loadFormulas = async () => {
    setLoading(true);
    try {
      const data = await fetchFormulas();
      setStrategies(data.strategies);
      setMetrics(data.metrics);
    } catch (err) {
      console.error('加载公式失败', err);
    } finally {
      setLoading(false);
    }
  };

  const items = activeTab === 'strategies' ? strategies : metrics;

  return (
    <div className="glass-card rounded-2xl overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full p-6 flex items-center justify-between hover:bg-white/5 transition-colors"
      >
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
            <BookOpen className="w-5 h-5 text-white" />
          </div>
          <div className="text-left">
            <h2 className="text-xl font-bold text-white">策略与公式说明</h2>
            <p className="text-sm text-gray-400">了解各策略原理与指标计算公式</p>
          </div>
        </div>
        {isOpen ? (
          <ChevronUp className="w-5 h-5 text-gray-400" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-400" />
        )}
      </button>

      {isOpen && (
        <div className="px-6 pb-6 border-t border-white/5 pt-4">
          <div className="flex gap-2 mb-4">
            <button
              onClick={() => setActiveTab('strategies')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'strategies'
                  ? 'bg-white/10 text-white'
                  : 'text-gray-400 hover:text-white hover:bg-white/5'
              }`}
            >
              交易策略
            </button>
            <button
              onClick={() => setActiveTab('metrics')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                activeTab === 'metrics'
                  ? 'bg-white/10 text-white'
                  : 'text-gray-400 hover:text-white hover:bg-white/5'
              }`}
            >
              指标公式
            </button>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-cyan-500" />
            </div>
          ) : (
            <div className="grid gap-3">
              {items.map((item, index) => (
                <div
                  key={index}
                  className="p-4 rounded-xl bg-white/5 border border-white/10 hover:bg-white/[0.08] transition-colors"
                >
                  <div className="flex items-center gap-3 mb-2">
                    {activeTab === 'strategies' && 'color' in item && (
                      <span
                        className="w-3 h-3 rounded-full"
                        style={{ backgroundColor: (item as StrategyFormula).color }}
                      />
                    )}
                    {activeTab === 'metrics' && (
                      <Calculator className="w-4 h-4 text-cyan-400" />
                    )}
                    <h3 className="font-semibold text-white">{item.name}</h3>
                  </div>
                  <p className="text-sm text-gray-400 mb-2">{item.description}</p>
                  <div className="px-3 py-2 rounded-lg bg-black/20 border border-white/5">
                    <code className="text-sm text-cyan-300 font-mono">{item.formula}</code>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
