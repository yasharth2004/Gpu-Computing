# GPU/CPU Scheduler Visualizer 🚀

An interactive, modern web application for visualizing and comparing GPU and CPU scheduling algorithms in real-time. Built with React, TypeScript, and Vite.

![GPU/CPU Scheduler](https://img.shields.io/badge/React-18.2-blue)
![TypeScript](https://img.shields.io/badge/TypeScript-5.2-blue)
![Vite](https://img.shields.io/badge/Vite-5.0-purple)

## ✨ Features

### 🎯 Core Functionality
- **Multiple Scheduling Algorithms**: FCFS, SJF, SRTF, Round Robin, Priority, Preemptive Priority, Multi-Level Queue
- **Dual Processor Support**: Switch between CPU and GPU scheduling modes
- **Real-time Visualization**: Interactive Gantt charts with smooth animations
- **Performance Metrics**: Live calculation of waiting time, turnaround time, response time, utilization, and throughput
- **Algorithm Comparison**: Side-by-side comparison of all algorithms with detailed charts

### 🎨 Modern UI
- **Gradient Backgrounds**: Beautiful purple/pink gradients with glassmorphism effects
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Smooth Animations**: Framer Motion animations for enhanced user experience
- **Interactive Charts**: Recharts integration for bar, line, and radar charts
- **Dark Theme**: Eye-friendly dark mode with customizable color schemes

### 🔧 Advanced Features
- **GPU-Optimized Algorithms**: Special implementations with parallel streams and warp scheduling
- **Random Process Generation**: Quickly test with randomly generated process sets
- **Time Quantum Control**: Adjustable time quantum for Round Robin scheduling
- **Process Management**: Easy add/remove processes with visual feedback
- **Real-time Metrics**: Live performance metric calculations

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm

### Installation

#### Option 1: Automatic Setup (Recommended for macOS)
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
./setup.sh
```

The setup script will:
- Install Homebrew (if not already installed)
- Install Node.js (if not already installed)
- Install all project dependencies
- Verify the installation

#### Option 2: Manual Setup

1. **Install Node.js**
   - Visit [nodejs.org](https://nodejs.org/) and download the LTS version
   - Or use Homebrew: `brew install node`

2. **Navigate to project directory**
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
```

3. **Install dependencies**
```bash
npm install
```

4. **Start the development server**
```bash
npm run dev
```

5. **Open your browser**
The app will automatically open at `http://localhost:3000`

### Build for Production
```bash
npm run build
npm run preview
```

## 📖 Usage Guide

### 1. Add Processes
- **Manual Entry**: Enter process name, arrival time, burst time, and priority
- **Random Generation**: Click "Random" to generate 5-10 random processes
- **Process Display**: View all added processes with color-coded indicators

### 2. Configure Scheduler
- **Select Processor Type**: Choose between CPU or GPU mode
- **Choose Algorithm**: Select from available scheduling algorithms
- **Adjust Time Quantum**: For Round Robin algorithms, set the time quantum (1-10)

### 3. Run Simulation
- **Single Run**: Click "Run Scheduler" to execute the selected algorithm
- **Compare All**: Click "Compare All" to run all algorithms and compare results

### 4. Analyze Results
- **Gantt Chart**: View process execution timeline with hover details
- **Performance Metrics**: See average times, utilization, and throughput
- **Process Table**: Detailed breakdown of each process's metrics
- **Comparison Charts**: Bar, line, and radar charts for algorithm comparison
- **Recommendations**: See which algorithm performs best for different metrics

## 🧮 Scheduling Algorithms

### CPU Algorithms
1. **FCFS** (First Come First Serve): Processes execute in arrival order
2. **SJF** (Shortest Job First): Shortest burst time first
3. **SRTF** (Shortest Remaining Time First): Preemptive SJF
4. **Round Robin**: Equal time quantum for each process
5. **Priority**: Higher priority processes execute first
6. **Preemptive Priority**: Can preempt lower priority processes

### GPU Algorithms
1. **GPU FCFS**: Parallel execution with multiple streams (4 streams)
2. **GPU SJF**: Shortest job first with stream management
3. **GPU Round Robin**: Warp scheduling with 32-thread warps
4. **GPU Priority**: Priority scheduling with parallel streams
5. **GPU MLQ** (Multi-Level Queue): Multiple priority queues with different strategies

## 📊 Performance Metrics

- **Average Waiting Time**: Average time processes wait in ready queue
- **Average Turnaround Time**: Average total time from arrival to completion
- **Average Response Time**: Average time from arrival to first execution
- **CPU/GPU Utilization**: Percentage of time processor is busy
- **Throughput**: Number of processes completed per time unit

## 🎨 Technology Stack

- **Frontend Framework**: React 18.2
- **Language**: TypeScript 5.2
- **Build Tool**: Vite 5.0
- **Styling**: Tailwind CSS 3.3
- **Animations**: Framer Motion 10.16
- **Charts**: Recharts 2.10
- **Icons**: Lucide React

## 🏗️ Project Structure

```
GPU project/
├── src/
│   ├── components/
│   │   ├── ProcessInput.tsx          # Process management UI
│   │   ├── SchedulerControls.tsx     # Algorithm selection & config
│   │   ├── GanttChart.tsx            # Timeline visualization
│   │   ├── MetricsDisplay.tsx        # Performance metrics
│   │   └── ComparisonCharts.tsx      # Comparison graphs
│   ├── schedulers/
│   │   ├── cpuSchedulers.ts          # CPU scheduling algorithms
│   │   └── gpuSchedulers.ts          # GPU scheduling algorithms
│   ├── types/
│   │   └── scheduler.ts              # TypeScript interfaces
│   ├── App.tsx                       # Main application
│   ├── main.tsx                      # Entry point
│   └── index.css                     # Global styles
├── public/                           # Static assets
├── package.json                      # Dependencies
├── vite.config.ts                   # Vite configuration
├── tailwind.config.js               # Tailwind configuration
└── tsconfig.json                    # TypeScript configuration
```

## 🔬 Educational Use

This project is perfect for:
- **Operating Systems Courses**: Visualize scheduling concepts
- **Computer Architecture**: Understand CPU vs GPU scheduling
- **Performance Analysis**: Compare algorithm efficiency
- **Algorithm Studies**: See real-time execution patterns

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📝 License

MIT License - feel free to use this project for educational purposes.

## 🎓 Course Project

This is a GPU course project demonstrating the differences between CPU and GPU scheduling algorithms with modern visualization techniques.

---

**Made with ❤️ for GPU/CPU Scheduling Education**
