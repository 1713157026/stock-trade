## 1. 架构设计

```mermaid
graph TD
    subgraph "前端 (React + TypeScript + Vite)"
        A["App 主组件"] --> B["控制面板组件"]
        A --> C["策略图表组件"]
        A --> D["指标表格组件"]
        A --> E["公式说明组件"]
        B --> F["股票选择/输入"]
        B --> G["日期选择器"]
        B --> H["费率配置"]
        B --> I["数据上传"]
        C --> J["ECharts 图表 (累计收益/回撤/日收益)"]
    end

    subgraph "后端 (Flask + Python)"
        K["Flask API 服务"] --> L["数据获取模块"]
        K --> M["策略回测模块"]
        K --> N["指标计算模块"]
        L --> O["yfinance 在线数据"]
        L --> P["CSV 上传数据"]
        M --> Q["日内交易策略"]
        M --> R["隔夜交易策略"]
        M --> S["长期持有策略"]
    end

    F -. REST API .-> K
    G -. REST API .-> K
    H -. REST API .-> K
    I -. REST API .-> K
    K -. JSON 数据 .-> C
    K -. JSON 数据 .-> D
```

## 2. 技术栈说明

| 层级 | 技术选型 | 说明 |
|-----|---------|------|
| **前端框架** | React 18 + TypeScript | 组件化开发，类型安全 |
| **构建工具** | Vite 5 | 快速开发，热更新 |
| **样式方案** | Tailwind CSS 3 | 原子化 CSS，快速开发 |
| **图表库** | ECharts 5 | 专业级数据可视化图表 |
| **状态管理** | Zustand | 轻量级状态管理 |
| **UI 组件** | lucide-react | 图标库 |
| **后端框架** | Flask 3 | 轻量级 Python Web 框架 |
| **数据获取** | yfinance 0.2+ | Yahoo Finance 股票数据 |
| **数据处理** | pandas + numpy | 金融数据处理与计算 |

## 3. 目录结构

```
stock/
├── frontend/                    # 前端项目 (React + Vite)
│   ├── src/
│   │   ├── components/         # 通用组件
│   │   ├── pages/              # 页面组件
│   │   ├── hooks/              # 自定义 Hooks
│   │   ├── utils/              # 工具函数
│   │   ├── store/              # 状态管理 (Zustand)
│   │   ├── types/              # TypeScript 类型定义
│   │   ├── App.tsx             # 根组件
│   │   └── main.tsx            # 入口文件
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
├── app.py                      # Flask 后端入口
├── data_fetcher.py             # 数据获取模块 (已有)
├── strategies.py               # 策略模块 (已有)
├── metrics.py                  # 指标模块 (已有)
├── visualization.py            # 可视化模块 (已有)
├── requirements.txt            # Python 依赖
└── .trae/
    └── documents/              # 项目文档
```

## 4. API 接口定义

### 4.1 回测接口

**POST** `/api/backtest`

请求参数：
```typescript
interface BacktestRequest {
  ticker: string;           // 股票代码
  startDate?: string;       // 开始日期 YYYY-MM-DD
  endDate?: string;         // 结束日期 YYYY-MM-DD
  period?: string;          // 时间周期 (1y, 3y, 5y 等)
  commissionRate: number;   // 手续费率 (如 0.001 表示 0.1%)
  riskFreeRate: number;     // 无风险利率 (如 0.02 表示 2%)
  useSample?: boolean;      // 是否使用示例数据
}
```

响应数据：
```typescript
interface BacktestResponse {
  ticker: string;
  dateRange: {
    start: string;
    end: string;
  };
  strategies: {
    [strategyName: string]: {
      dailyReturns: { date: string; return: number; cumulative: number }[];
      drawdowns: { date: string; drawdown: number }[];
      metrics: {
        totalReturn: number;
        annualizedReturn: number;
        maxDrawdown: number;
        winRate: number;
        annualizedVolatility: number;
        sharpeRatio: number;
      };
    };
  };
}
```

### 4.2 CSV 上传接口

**POST** `/api/upload`

请求：multipart/form-data，包含 CSV 文件

响应：同回测接口

### 4.3 股票搜索接口

**GET** `/api/search?q=keyword`

## 5. 数据模型

### 5.1 策略数据模型

```typescript
interface StrategyData {
  name: string;
  color: string;
  dailyReturns: DailyReturn[];
  metrics: StrategyMetrics;
}

interface DailyReturn {
  date: string;       // YYYY-MM-DD
  return: number;     // 日收益率
  cumulative: number; // 累计收益倍数
  drawdown: number;   // 回撤率
}

interface StrategyMetrics {
  totalReturn: number;
  annualizedReturn: number;
  maxDrawdown: number;
  winRate: number;
  annualizedVolatility: number;
  sharpeRatio: number;
}
```

### 5.2 配置参数模型

```typescript
interface BacktestConfig {
  ticker: string;
  startDate?: string;
  endDate?: string;
  period: string;
  commissionRate: number;
  riskFreeRate: number;
  dataSource: 'online' | 'upload' | 'sample';
}
```

## 6. 核心功能模块

### 6.1 前端模块

| 模块 | 职责 | 关键文件 |
|-----|------|---------|
| 控制面板 | 用户输入参数、上传数据 | `src/components/ControlPanel.tsx` |
| 策略图表 | ECharts 图表渲染与交互 | `src/components/StrategyChart.tsx` |
| 指标表格 | 策略指标对比展示 | `src/components/MetricsTable.tsx` |
| 公式说明 | 策略与指标公式说明 | `src/components/FormulaGuide.tsx` |
| API 层 | 与后端通信 | `src/utils/api.ts` |
| 状态管理 | 全局状态管理 | `src/store/useBacktestStore.ts` |

### 6.2 后端模块

| 模块 | 职责 | 关键文件 |
|-----|------|---------|
| API 路由 | REST API 接口定义 | `app.py` |
| 数据获取 | 在线数据/CSV数据/示例数据 | `data_fetcher.py` |
| 策略计算 | 3 种策略回测计算 | `strategies.py` |
| 指标计算 | 回测指标计算 | `metrics.py` |
