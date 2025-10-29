# Project File Structure

```
GPU project/
│
├── 📦 package.json                    # Dependencies & scripts
├── ⚙️  vite.config.ts                 # Vite configuration
├── 📘 tsconfig.json                   # TypeScript config
├── 📘 tsconfig.node.json              # TypeScript Node config
├── 🎨 tailwind.config.js              # Tailwind CSS config
├── 🎨 postcss.config.js               # PostCSS config
├── 🚫 .gitignore                      # Git ignore rules
├── 🔧 setup.sh                        # Installation script
├── 💾 scheduler.db                    # SQLite database
│
├── 📄 index.html                      # Entry HTML
│
├── 📚 Documentation/
│   ├── README.md                      # Main documentation
│   ├── PROJECT_OVERVIEW.md            # Detailed guide
│   ├── QUICKSTART.md                  # Quick start guide
│   ├── SUMMARY.md                     # Project summary
│   └── STRUCTURE.md                   # This file
│
└── src/                               # Source code
    │
    ├── 🎯 main.tsx                    # App entry point
    ├── 🎨 App.tsx                     # Main component
    ├── 💅 index.css                   # Global styles
    │
    ├── 📊 types/
    │   └── scheduler.ts               # TypeScript interfaces
    │       ├── Process
    │       ├── SchedulerResult
    │       ├── GanttItem
    │       ├── SchedulerAlgorithm
    │       └── SimulationConfig
    │
    ├── 🧮 schedulers/
    │   │
    │   ├── cpuSchedulers.ts           # CPU algorithms
    │   │   ├── fcfsScheduler()
    │   │   ├── sjfScheduler()
    │   │   ├── srtfScheduler()
    │   │   ├── roundRobinScheduler()
    │   │   ├── priorityScheduler()
    │   │   └── preemptivePriorityScheduler()
    │   │
    │   └── gpuSchedulers.ts           # GPU algorithms
    │       ├── gpuFCFSScheduler()
    │       ├── gpuSJFScheduler()
    │       ├── gpuRoundRobinScheduler()
    │       ├── gpuPriorityScheduler()
    │       └── gpuMLQScheduler()
    │
    └── 🧩 components/
        │
        ├── ProcessInput.tsx           # Process management
        │   ├── Add processes manually
        │   ├── Random generation
        │   ├── Process list display
        │   └── Delete processes
        │
        ├── SchedulerControls.tsx      # Algorithm controls
        │   ├── Processor type selector
        │   ├── Algorithm dropdown
        │   ├── Time quantum slider
        │   ├── Run scheduler button
        │   ├── Compare all button
        │   └── Algorithm info display
        │
        ├── GanttChart.tsx              # Timeline visualization
        │   ├── Time scale display
        │   ├── Process execution bars
        │   ├── Hover tooltips
        │   └── Process legend
        │
        ├── MetricsDisplay.tsx          # Performance metrics
        │   ├── 5 metric cards
        │   ├── Process details table
        │   └── Animated counters
        │
        └── ComparisonCharts.tsx        # Algorithm comparison
            ├── Bar chart (times)
            ├── Line chart (performance)
            ├── Radar chart (overall)
            └── Best algorithm summary
```

## Component Hierarchy

```
App (Main Application)
│
├── Header
│   ├── Logo & Title
│   └── Processor Mode Badge
│
├── Main Content
│   │
│   ├── Input Section
│   │   └── ProcessInput Component
│   │       ├── Add Process Form
│   │       ├── Random Generator Button
│   │       └── Process List
│   │
│   ├── Control Section
│   │   └── SchedulerControls Component
│   │       ├── Processor Type Selector
│   │       ├── Algorithm Dropdown
│   │       ├── Time Quantum Slider
│   │       ├── Action Buttons
│   │       └── Algorithm Info Box
│   │
│   └── Results Section (conditional)
│       ├── GanttChart Component
│       │   ├── Timeline Scale
│       │   ├── Process Bars
│       │   └── Legend
│       │
│       ├── MetricsDisplay Component
│       │   ├── Metric Cards (5)
│       │   └── Process Table
│       │
│       └── ComparisonCharts Component (conditional)
│           ├── Bar Chart
│           ├── Line Chart
│           ├── Radar Chart
│           └── Recommendations
│
└── Footer
    └── Copyright Notice
```

## Data Flow

```
User Input
    ↓
ProcessInput Component
    ↓
[processes] state in App
    ↓
SchedulerControls Component
    ↓
Scheduler Functions (CPU/GPU)
    ↓
[result] state in App
    ↓
    ├─→ GanttChart Component
    ├─→ MetricsDisplay Component
    └─→ ComparisonCharts Component (if comparing)
         ↓
    Visual Output to User
```

## Algorithm Flow

```
Process Input
    ↓
Algorithm Selection
    ↓
┌─────────────────┐
│  CPU Mode?      │
└─────┬───────────┘
      │
   Yes│    No
      │     │
      │     └─→ GPU Schedulers
      │           ├─ gpuFCFSScheduler()
      │           ├─ gpuSJFScheduler()
      │           ├─ gpuRoundRobinScheduler()
      │           ├─ gpuPriorityScheduler()
      │           └─ gpuMLQScheduler()
      │
      └─→ CPU Schedulers
            ├─ fcfsScheduler()
            ├─ sjfScheduler()
            ├─ srtfScheduler()
            ├─ roundRobinScheduler()
            ├─ priorityScheduler()
            └─ preemptivePriorityScheduler()
    ↓
Calculate Metrics
    ├─ Waiting Time
    ├─ Turnaround Time
    ├─ Response Time
    ├─ Utilization
    └─ Throughput
    ↓
Generate Gantt Chart
    ↓
Return SchedulerResult
    ↓
Update UI Components
```

## State Management

```
App Component State:
│
├── processes: Process[]
│   └── List of all added processes
│
├── algorithm: SchedulerAlgorithm
│   └── Currently selected algorithm
│
├── processorType: ProcessorType
│   └── 'CPU' or 'GPU'
│
├── timeQuantum: number
│   └── For Round Robin (1-10)
│
├── result: SchedulerResult | null
│   └── Current simulation result
│
├── comparisonResults: Map<string, SchedulerResult>
│   └── Results from "Compare All"
│
└── isAnimating: boolean
    └── Animation state flag
```

## Key Technologies

```
Frontend Stack:
│
├── React 18.2
│   └── Component-based UI
│
├── TypeScript 5.2
│   └── Type safety
│
├── Vite 5.0
│   └── Fast build tool
│
├── Tailwind CSS 3.3
│   └── Utility-first styling
│
├── Framer Motion 10.16
│   └── Smooth animations
│
├── Recharts 2.10
│   └── Chart library
│
└── Lucide React
    └── Modern icons
```

## File Sizes (Approximate)

```
Component Files:
├── ProcessInput.tsx        ~4 KB
├── SchedulerControls.tsx   ~6 KB
├── GanttChart.tsx          ~3 KB
├── MetricsDisplay.tsx      ~4 KB
└── ComparisonCharts.tsx    ~5 KB

Scheduler Files:
├── cpuSchedulers.ts        ~12 KB
└── gpuSchedulers.ts        ~10 KB

Config Files:
├── package.json            ~1 KB
├── vite.config.ts          ~0.3 KB
├── tsconfig.json           ~0.5 KB
└── tailwind.config.js      ~1 KB

Documentation:
├── README.md               ~8 KB
├── PROJECT_OVERVIEW.md     ~15 KB
├── QUICKSTART.md           ~10 KB
└── SUMMARY.md              ~12 KB
```

## Build Output

```
Production Build:
│
dist/
├── index.html              # Entry HTML
├── assets/
│   ├── index-[hash].js     # ~150 KB (minified)
│   ├── index-[hash].css    # ~30 KB (minified)
│   └── vendor-[hash].js    # ~180 KB (React, libs)
└── vite.svg                # Favicon

Total Size: ~360 KB (before gzip)
Gzipped: ~100 KB
```

## Development vs Production

```
Development Mode:
├── Hot Module Replacement (HMR)
├── Source maps enabled
├── Fast refresh
├── Unminified code
└── Port: 3000

Production Mode:
├── Minified code
├── Tree-shaking applied
├── Code splitting
├── Optimized assets
└── Ready for deployment
```

## npm Scripts

```
package.json scripts:
│
├── npm run dev
│   └── Start development server (Vite)
│
├── npm run build
│   └── Build for production (TypeScript + Vite)
│
├── npm run preview
│   └── Preview production build
│
└── npm run lint
    └── Check code quality (ESLint)
```

## Dependencies Tree

```
Main Dependencies:
├── react (Core)
├── react-dom (DOM rendering)
├── recharts (Charts)
│   └── requires: react, react-dom
├── framer-motion (Animations)
│   └── requires: react, react-dom
├── lucide-react (Icons)
│   └── requires: react
└── clsx (Class utilities)

Dev Dependencies:
├── @vitejs/plugin-react (Vite plugin)
├── typescript (Type checking)
├── tailwindcss (CSS framework)
├── postcss (CSS processing)
├── autoprefixer (CSS prefixing)
└── eslint (Code linting)
```

## Browser Compatibility

```
Supported Browsers:
├── Chrome 90+
├── Firefox 88+
├── Safari 14+
├── Edge 90+
└── Opera 76+

Features Used:
├── ES2020 (JavaScript)
├── CSS Grid
├── CSS Flexbox
├── CSS Custom Properties
└── Modern DOM APIs
```
