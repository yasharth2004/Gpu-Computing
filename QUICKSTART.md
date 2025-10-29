# Quick Start Guide 🚀

Welcome to the GPU/CPU Scheduler Visualizer! This guide will help you get started quickly.

## 📋 Prerequisites Check

Before starting, ensure you have:
- ✅ macOS (or any Unix-based system)
- ✅ Terminal access
- ✅ Internet connection

## ⚡ Installation Steps

### Step 1: Open Terminal
Press `Cmd + Space`, type "Terminal", and press Enter

### Step 2: Navigate to Project
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
```

### Step 3: Run Setup Script
```bash
./setup.sh
```

This will:
1. Check for Homebrew (install if missing)
2. Check for Node.js (install if missing)
3. Install all project dependencies

### Step 4: Start the Application
```bash
npm run dev
```

The application will automatically open in your browser at `http://localhost:3000`

## 🎮 Using the Application

### Part 1: Adding Processes

#### Option A: Manual Entry
1. Enter **Process Name** (e.g., "Video Encoding")
2. Enter **Arrival Time** (when process arrives, e.g., 0)
3. Enter **Burst Time** (how long it takes, e.g., 5)
4. Enter **Priority** (1 = highest priority, e.g., 2)
5. Click **"Add Process"** button

#### Option B: Quick Test
1. Click the **"Random"** button
2. This generates 5-10 random processes automatically
3. Perfect for quick testing!

### Part 2: Configuring the Scheduler

#### Choose Processor Type
- **CPU Scheduler**: Traditional sequential processing
- **GPU Scheduler**: Parallel processing with multiple streams

#### Select Algorithm
**CPU Algorithms:**
- FCFS: First Come First Serve
- SJF: Shortest Job First
- SRTF: Shortest Remaining Time First
- Round Robin: Time-sliced execution
- Priority: Based on priority values
- Preemptive Priority: Can interrupt lower priority

**GPU Algorithms:**
- FCFS: Parallel stream execution
- SJF: Shortest job with streams
- Round Robin: Warp-based scheduling
- Priority: Priority with parallel streams
- MLQ: Multi-level queue system

#### Adjust Time Quantum (for Round Robin)
- Use the slider to set time quantum (1-10)
- Affects how long each process runs before switching

### Part 3: Running Simulations

#### Single Algorithm Run
1. Click **"Run Scheduler"** button
2. Watch the animated Gantt chart appear
3. View performance metrics below

#### Compare All Algorithms
1. Click **"Compare All"** button
2. See side-by-side comparison of all algorithms
3. Charts show which algorithm performs best

### Part 4: Understanding Results

#### Gantt Chart
- **Horizontal bars**: Show when each process runs
- **Colors**: Each process has a unique color
- **Timeline**: Numbers at top show time units
- **Hover**: Hover over bars for details

#### Performance Metrics
- **Avg Waiting Time**: Lower is better (less time waiting)
- **Avg Turnaround Time**: Lower is better (faster completion)
- **Avg Response Time**: Lower is better (faster first response)
- **Utilization**: Higher is better (processor stays busy)
- **Throughput**: Higher is better (more processes done)

#### Comparison Charts
- **Bar Chart**: Compare average times across algorithms
- **Line Chart**: Compare utilization and throughput
- **Recommendations**: See which algorithm wins in each category

## 🎯 Example Workflow

### Experiment 1: Basic Test
```
1. Click "Random" to generate processes
2. Select "CPU" mode
3. Choose "FCFS" algorithm
4. Click "Run Scheduler"
5. Observe the Gantt chart and metrics
```

### Experiment 2: Algorithm Comparison
```
1. Add 5-10 processes (manual or random)
2. Select "CPU" mode
3. Click "Compare All"
4. Study the comparison charts
5. Note which algorithm performs best
```

### Experiment 3: CPU vs GPU
```
1. Use the same set of processes
2. Run "CPU" mode with FCFS
3. Note the metrics (write them down)
4. Switch to "GPU" mode with FCFS
5. Compare the results
6. GPU should show better throughput and utilization
```

### Experiment 4: Time Quantum Effect
```
1. Add processes with mixed burst times
2. Select "Round Robin" algorithm
3. Set time quantum to 1, run scheduler
4. Set time quantum to 5, run scheduler
5. Set time quantum to 10, run scheduler
6. Compare how quantum affects performance
```

## 🔧 Troubleshooting

### Problem: npm command not found
**Solution**: Run `./setup.sh` to install Node.js

### Problem: Port 3000 already in use
**Solution**: 
```bash
# Kill the process using port 3000
lsof -ti:3000 | xargs kill -9
# Or change the port in vite.config.ts
```

### Problem: Page won't load
**Solution**: 
1. Check terminal for errors
2. Try `npm install` again
3. Clear browser cache
4. Try different browser

### Problem: Charts not showing
**Solution**: 
1. Make sure you've added processes
2. Click "Run Scheduler" or "Compare All"
3. Check browser console for errors (F12)

## 📚 Learning Tips

### Understanding Metrics

**Waiting Time = Turnaround Time - Burst Time**
- Time spent waiting in queue before execution

**Turnaround Time = Completion Time - Arrival Time**
- Total time from arrival to completion

**Response Time = First Execution Time - Arrival Time**
- Time until process first gets CPU

**Utilization = (Total Burst Time / Total Time) × 100**
- Percentage of time processor is busy

**Throughput = Processes Completed / Total Time**
- Number of processes finished per time unit

### Best Practices

1. **Start Simple**: Begin with 3-5 processes to understand basics
2. **Compare Visually**: Use Gantt chart to see execution patterns
3. **Test Extremes**: Try very short and very long burst times
4. **Priority Testing**: Use same process set with different priorities
5. **Document Observations**: Write down what you notice

### Educational Scenarios

#### Scenario 1: Convoy Effect
```
Processes:
- P1: Arrival=0, Burst=20
- P2: Arrival=1, Burst=2
- P3: Arrival=2, Burst=2
Algorithm: FCFS
Observation: Short processes wait for long process
```

#### Scenario 2: Starvation
```
Keep adding high priority processes
Low priority process never runs
Algorithm: Priority Scheduling
```

#### Scenario 3: Optimal Time Quantum
```
Same processes, different quantum values
Find the sweet spot for your workload
Algorithm: Round Robin
```

## 🎨 Customization

### Changing Colors
Edit `src/components/ProcessInput.tsx`:
```typescript
const COLORS = [
  '#8B5CF6', // Purple
  '#EC4899', // Pink
  '#F59E0B', // Orange
  // Add more colors here
];
```

### Adding Custom Processes
You can modify the random generation in `ProcessInput.tsx`:
```typescript
burstTime: Math.floor(Math.random() * 15) + 1, // Change range
```

## 📱 Keyboard Shortcuts

- **Refresh**: `Cmd + R` (reload page)
- **DevTools**: `Cmd + Option + I` (inspect elements)
- **Clear Console**: `Cmd + K` (in browser console)

## 🎓 Next Steps

After mastering the basics:
1. Read `PROJECT_OVERVIEW.md` for detailed algorithm explanations
2. Explore the source code in `src/` directory
3. Try modifying algorithms in `src/schedulers/`
4. Experiment with adding new features
5. Share your findings with classmates!

## 💡 Pro Tips

1. **Use Compare All**: Best way to understand algorithm differences
2. **Watch Animations**: Gantt chart animations show execution order
3. **Read Tooltips**: Hover over metrics for explanations
4. **Try Edge Cases**: Empty processes, same arrival times, etc.
5. **GPU Mode**: Notice parallel execution in Gantt chart

---

**Happy Learning! 🎓**

For detailed technical information, see `README.md` and `PROJECT_OVERVIEW.md`
