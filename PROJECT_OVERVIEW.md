# GPU/CPU Scheduler Visualizer - Project Overview

## 🎓 Educational Purpose

This interactive web application demonstrates the fundamental differences between CPU and GPU scheduling algorithms through real-time visualization and performance comparison. It's designed as a comprehensive educational tool for understanding parallel processing concepts in modern computing.

## 🔍 Key Learning Objectives

### 1. **Understanding Scheduling Algorithms**
- First Come First Serve (FCFS)
- Shortest Job First (SJF)
- Shortest Remaining Time First (SRTF)
- Round Robin (RR)
- Priority Scheduling
- Multi-Level Queue (MLQ)

### 2. **CPU vs GPU Architecture**
- **CPU Scheduling**: Sequential, single-threaded execution model
- **GPU Scheduling**: Parallel execution with multiple streams and warps
- **Performance Trade-offs**: Understanding when to use each processor type

### 3. **Performance Metrics**
- **Waiting Time**: Time spent in ready queue
- **Turnaround Time**: Total time from arrival to completion
- **Response Time**: Time to first execution
- **Utilization**: Processor busy percentage
- **Throughput**: Processes completed per time unit

## 🏗️ Technical Architecture

### Frontend Stack
```
React + TypeScript + Vite
├── Components (UI Layer)
│   ├── ProcessInput: Process management interface
│   ├── SchedulerControls: Algorithm selection & configuration
│   ├── GanttChart: Timeline visualization
│   ├── MetricsDisplay: Performance statistics
│   └── ComparisonCharts: Algorithm comparison graphs
├── Schedulers (Business Logic)
│   ├── cpuSchedulers.ts: CPU algorithm implementations
│   └── gpuSchedulers.ts: GPU algorithm implementations
└── Types (Data Models)
    └── scheduler.ts: TypeScript interfaces
```

### Styling & Animation
- **Tailwind CSS**: Utility-first CSS framework
- **Framer Motion**: Animation library
- **Recharts**: Chart visualization library
- **Lucide Icons**: Modern icon set

## 📊 Algorithm Implementations

### CPU Schedulers

#### 1. FCFS (First Come First Serve)
```typescript
// Processes execute in arrival order
// Simple but can cause convoy effect
fcfsScheduler(processes: Process[]): SchedulerResult
```

#### 2. SJF (Shortest Job First)
```typescript
// Shortest burst time executes first
// Minimizes average waiting time
// Can cause starvation
sjfScheduler(processes: Process[]): SchedulerResult
```

#### 3. SRTF (Shortest Remaining Time First)
```typescript
// Preemptive version of SJF
// Process with shortest remaining time executes
srtfScheduler(processes: Process[]): SchedulerResult
```

#### 4. Round Robin
```typescript
// Each process gets equal time quantum
// Fair scheduling but higher turnaround
roundRobinScheduler(processes: Process[], timeQuantum: number): SchedulerResult
```

#### 5. Priority Scheduling
```typescript
// Higher priority processes execute first
// Can cause starvation of low priority
priorityScheduler(processes: Process[]): SchedulerResult
preemptivePriorityScheduler(processes: Process[]): SchedulerResult
```

### GPU Schedulers

#### 1. GPU FCFS with Parallel Streams
```typescript
// Parallel execution with 4 streams
// Each stream can handle one process
gpuFCFSScheduler(processes: Process[], parallelStreams: number): SchedulerResult
```

#### 2. GPU SJF with Stream Management
```typescript
// Shortest job first with parallel streams
// Optimizes for minimal waiting time
gpuSJFScheduler(processes: Process[], parallelStreams: number): SchedulerResult
```

#### 3. GPU Round Robin with Warp Scheduling
```typescript
// Warp size = 32 threads (like CUDA)
// Processes grouped into warps for parallel execution
gpuRoundRobinScheduler(processes: Process[], timeQuantum: number, warpSize: number): SchedulerResult
```

#### 4. GPU Priority with Streams
```typescript
// Priority scheduling across multiple streams
// High priority processes get preferential treatment
gpuPriorityScheduler(processes: Process[], parallelStreams: number): SchedulerResult
```

#### 5. GPU Multi-Level Queue
```typescript
// Multiple queues with different scheduling strategies
// System queue: FCFS, Interactive: Round Robin, Batch: SJF
gpuMLQScheduler(processes: Process[], timeQuantum: number): SchedulerResult
```

## 🎨 User Interface Features

### 1. Process Management
- Add processes with custom attributes (arrival, burst, priority)
- Random process generation for quick testing
- Visual color coding for easy tracking
- Real-time process list with edit/delete capabilities

### 2. Interactive Controls
- Switch between CPU and GPU modes
- Algorithm selection dropdown
- Time quantum slider for Round Robin
- Single run or compare all algorithms

### 3. Visual Feedback
- Animated Gantt charts showing execution timeline
- Color-coded process bars
- Hover tooltips with detailed information
- Smooth transitions and animations

### 4. Performance Dashboard
- Real-time metric calculations
- Bar charts for time comparisons
- Line charts for utilization trends
- Radar charts for overall performance
- Recommendation system for best algorithm

### 5. Comparison Tools
- Side-by-side algorithm comparison
- Multiple chart types (bar, line, radar)
- Best algorithm recommendations
- Detailed process tables

## 🔬 Key Differences: CPU vs GPU Scheduling

### CPU Scheduling Characteristics
- **Sequential Execution**: One process at a time (typically)
- **Context Switching**: Overhead from switching between processes
- **Optimization Goal**: Minimize waiting and turnaround time
- **Best For**: General-purpose tasks, I/O-bound processes

### GPU Scheduling Characteristics
- **Parallel Execution**: Multiple processes simultaneously
- **Stream Management**: 4+ parallel streams
- **Warp Scheduling**: Groups of 32 threads (CUDA-like)
- **Optimization Goal**: Maximize throughput and utilization
- **Best For**: Data-parallel tasks, compute-intensive workloads

### Performance Comparison Insights

| Metric | CPU Scheduling | GPU Scheduling |
|--------|----------------|----------------|
| Throughput | Lower (sequential) | Higher (parallel) |
| Context Switch | Higher overhead | Lower overhead |
| Utilization | 50-80% typical | 80-95% achievable |
| Best Algorithm | SRTF for responsiveness | MLQ for mixed workloads |
| Latency | Lower (immediate response) | Higher (batch processing) |
| Scalability | Limited by cores | Scales with streams/warps |

## 📈 Educational Demonstrations

### Experiment 1: Convoy Effect in FCFS
**Setup**: Add one long process (burst=20) followed by multiple short processes (burst=2)
**Observation**: Short processes wait unnecessarily long
**Learning**: FCFS can lead to poor average waiting time

### Experiment 2: Starvation in Priority Scheduling
**Setup**: Add high priority processes continuously while low priority processes wait
**Observation**: Low priority processes never execute
**Learning**: Priority scheduling needs aging mechanism

### Experiment 3: Time Quantum Impact in Round Robin
**Setup**: Run same processes with quantum=1, 5, and 10
**Observation**: 
- Low quantum: High context switch overhead
- High quantum: Approaches FCFS behavior
**Learning**: Optimal quantum depends on process characteristics

### Experiment 4: GPU Parallelism Advantage
**Setup**: Compare CPU FCFS vs GPU FCFS with 10+ processes
**Observation**: GPU completes faster due to parallel streams
**Learning**: GPU excels at parallel task execution

### Experiment 5: Algorithm Comparison
**Setup**: Click "Compare All" with varied process mix
**Observation**: Different algorithms excel in different metrics
**Learning**: No single "best" algorithm - context matters

## 🎯 Usage Scenarios

### Scenario 1: Short Interactive Processes
**Process Mix**: Short burst times (1-5), frequent arrivals
**Best CPU Algorithm**: SRTF or Round Robin (low quantum)
**Best GPU Algorithm**: GPU Round Robin with warp scheduling
**Why**: Quick response time for interactive tasks

### Scenario 2: Mixed Workload
**Process Mix**: Varied burst times (1-20), different priorities
**Best CPU Algorithm**: Multi-Level Queue with aging
**Best GPU Algorithm**: GPU MLQ with priority streams
**Why**: Balances responsiveness and throughput

### Scenario 3: Batch Processing
**Process Mix**: Long burst times (10-30), batch arrivals
**Best CPU Algorithm**: SJF or Priority
**Best GPU Algorithm**: GPU FCFS with parallel streams
**Why**: Maximizes throughput, latency less critical

### Scenario 4: Real-Time System
**Process Mix**: Strict deadlines, high priorities
**Best CPU Algorithm**: Preemptive Priority
**Best GPU Algorithm**: GPU Priority with fast streams
**Why**: Ensures critical processes meet deadlines

## 📝 Project Features Checklist

- ✅ CPU Scheduler Implementations (6 algorithms)
- ✅ GPU Scheduler Implementations (5 algorithms)
- ✅ Interactive Process Management
- ✅ Real-time Gantt Chart Visualization
- ✅ Performance Metrics Dashboard
- ✅ Algorithm Comparison Tools
- ✅ Responsive Modern UI
- ✅ Smooth Animations
- ✅ Chart Visualizations (Bar, Line, Radar)
- ✅ Educational Documentation
- ⬜ Database Integration (Optional)
- ⬜ Export Results (Future Enhancement)
- ⬜ Save/Load Configurations (Future Enhancement)

## 🚀 Getting Started

1. **Install Node.js** (if not already installed)
2. **Run setup script**: `./setup.sh`
3. **Start dev server**: `npm run dev`
4. **Open browser**: Navigate to `http://localhost:3000`
5. **Add processes**: Use manual entry or random generation
6. **Select algorithm**: Choose CPU or GPU mode and algorithm
7. **Run simulation**: Click "Run Scheduler" or "Compare All"
8. **Analyze results**: Study Gantt chart, metrics, and comparisons

## 🎓 Learning Resources

### Recommended Reading
1. Operating System Concepts (Silberschatz, Galvin, Gagne)
2. CUDA Programming Guide (NVIDIA)
3. Modern Operating Systems (Andrew Tanenbaum)

### Key Concepts to Explore
- Process Control Block (PCB)
- Context Switching
- CPU Burst vs I/O Burst
- Preemptive vs Non-preemptive Scheduling
- CUDA Thread Hierarchy (Grid, Block, Warp, Thread)
- GPU Memory Hierarchy
- Parallel Computing Patterns

## 🤝 Contributions & Extensions

### Possible Enhancements
1. **Additional Algorithms**: Earliest Deadline First (EDF), Rate Monotonic
2. **Database Integration**: Save/load simulation results
3. **Export Features**: PDF reports, CSV data export
4. **More Visualizations**: 3D charts, heat maps
5. **Mobile App**: React Native version
6. **Multi-GPU**: Simulate multiple GPU scheduling
7. **Real Process Data**: Import actual system process data
8. **Machine Learning**: Predict best algorithm for given workload

## 📞 Support

For questions or issues:
1. Check README.md for setup instructions
2. Review this document for algorithm explanations
3. Examine source code comments for implementation details

---

**Project Goal**: Provide an intuitive, interactive platform for understanding the fundamental differences between CPU and GPU scheduling algorithms through visualization and comparison.

**Educational Value**: Students can experiment with different algorithms, observe their behavior in real-time, and develop intuition for when to use each scheduling approach.

**Technical Achievement**: Modern web application demonstrating React, TypeScript, real-time visualization, and algorithm implementation skills.
