import { Process, SchedulerResult, GanttItem } from '../types/scheduler';

// Helper function to calculate metrics
function calculateMetrics(processes: Process[], ganttChart: GanttItem[]): Omit<SchedulerResult, 'processes' | 'ganttChart'> {
  const completedProcesses = processes.filter(p => p.completionTime !== undefined);
  const totalTime = Math.max(...ganttChart.map(g => g.endTime));
  
  const avgWaitingTime = completedProcesses.reduce((sum, p) => sum + (p.waitingTime || 0), 0) / completedProcesses.length;
  const avgTurnaroundTime = completedProcesses.reduce((sum, p) => sum + (p.turnaroundTime || 0), 0) / completedProcesses.length;
  const avgResponseTime = completedProcesses.reduce((sum, p) => sum + (p.responseTime || 0), 0) / completedProcesses.length;
  
  const totalBurstTime = processes.reduce((sum, p) => sum + p.burstTime, 0);
  const cpuUtilization = (totalBurstTime / totalTime) * 100;
  const throughput = completedProcesses.length / totalTime;

  return {
    avgWaitingTime: isNaN(avgWaitingTime) ? 0 : avgWaitingTime,
    avgTurnaroundTime: isNaN(avgTurnaroundTime) ? 0 : avgTurnaroundTime,
    avgResponseTime: isNaN(avgResponseTime) ? 0 : avgResponseTime,
    cpuUtilization: isNaN(cpuUtilization) ? 0 : cpuUtilization,
    throughput: isNaN(throughput) ? 0 : throughput
  };
}

// GPU-optimized FCFS with parallel execution capabilities
export function gpuFCFSScheduler(processes: Process[], parallelStreams: number = 4): SchedulerResult {
  const sortedProcesses = [...processes].sort((a, b) => a.arrivalTime - b.arrivalTime);
  const ganttChart: GanttItem[] = [];
  const streams: number[] = new Array(parallelStreams).fill(0);
  
  sortedProcesses.forEach(process => {
    // Find the stream that finishes earliest
    const streamIndex = streams.indexOf(Math.min(...streams));
    const startTime = Math.max(streams[streamIndex], process.arrivalTime);
    const endTime = startTime + process.burstTime;

    process.responseTime = startTime - process.arrivalTime;
    process.completionTime = endTime;
    process.turnaroundTime = process.completionTime - process.arrivalTime;
    process.waitingTime = process.turnaroundTime - process.burstTime;

    ganttChart.push({
      processId: process.id,
      processName: process.name,
      startTime,
      endTime,
      color: process.color
    });

    streams[streamIndex] = endTime;
  });

  const metrics = calculateMetrics(sortedProcesses, ganttChart);

  return {
    processes: sortedProcesses,
    ganttChart,
    ...metrics
  };
}

// GPU-optimized SJF with parallel streams
export function gpuSJFScheduler(processes: Process[], parallelStreams: number = 4): SchedulerResult {
  const remainingProcesses = [...processes].map(p => ({ ...p, remainingTime: p.burstTime }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  const streams: number[] = new Array(parallelStreams).fill(0);

  while (remainingProcesses.length > 0) {
    const streamIndex = streams.indexOf(Math.min(...streams));
    const currentTime = streams[streamIndex];
    
    const availableProcesses = remainingProcesses.filter(p => p.arrivalTime <= currentTime);

    if (availableProcesses.length === 0) {
      streams[streamIndex]++;
      continue;
    }

    availableProcesses.sort((a, b) => a.burstTime - b.burstTime);
    const process = availableProcesses[0];
    const index = remainingProcesses.indexOf(process);

    const startTime = currentTime;
    const endTime = currentTime + process.burstTime;

    process.responseTime = startTime - process.arrivalTime;
    process.completionTime = endTime;
    process.turnaroundTime = process.completionTime - process.arrivalTime;
    process.waitingTime = process.turnaroundTime - process.burstTime;

    ganttChart.push({
      processId: process.id,
      processName: process.name,
      startTime,
      endTime,
      color: process.color
    });

    streams[streamIndex] = endTime;
    completed.push(process);
    remainingProcesses.splice(index, 1);
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}

// GPU Round Robin with Warp Scheduling
export function gpuRoundRobinScheduler(processes: Process[], timeQuantum: number = 2, warpSize: number = 32): SchedulerResult {
  // Group processes into warps for parallel execution
  const allProcesses = [...processes].sort((a, b) => a.arrivalTime - b.arrivalTime).map(p => ({
    ...p,
    remainingTime: p.burstTime,
    firstResponse: false
  }));
  
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;
  const readyQueue: typeof allProcesses = [];
  let queue = [...allProcesses];

  while (queue.length > 0 || readyQueue.length > 0) {
    // Add arrived processes to ready queue
    while (queue.length > 0 && queue[0].arrivalTime <= currentTime) {
      readyQueue.push(queue.shift()!);
    }

    if (readyQueue.length === 0) {
      currentTime++;
      continue;
    }

    // Process a warp of processes in parallel
    const warp = readyQueue.splice(0, Math.min(warpSize, readyQueue.length));
    
    warp.forEach(process => {
      if (!process.firstResponse) {
        process.responseTime = currentTime - process.arrivalTime;
        process.firstResponse = true;
      }

      const executionTime = Math.min(timeQuantum, process.remainingTime);
      const startTime = currentTime;
      const endTime = currentTime + executionTime;

      ganttChart.push({
        processId: process.id,
        processName: process.name,
        startTime,
        endTime,
        color: process.color
      });

      process.remainingTime -= executionTime;
    });

    currentTime += timeQuantum;

    // Add newly arrived processes
    while (queue.length > 0 && queue[0].arrivalTime <= currentTime) {
      readyQueue.push(queue.shift()!);
    }

    // Re-queue processes that aren't finished
    warp.forEach(process => {
      if (process.remainingTime > 0) {
        readyQueue.push(process);
      } else {
        process.completionTime = currentTime;
        process.turnaroundTime = process.completionTime - process.arrivalTime;
        process.waitingTime = process.turnaroundTime - process.burstTime;
        completed.push(process);
      }
    });
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}

// GPU Priority Scheduling with Stream Management
export function gpuPriorityScheduler(processes: Process[], parallelStreams: number = 4): SchedulerResult {
  const remainingProcesses = [...processes].map(p => ({ ...p, remainingTime: p.burstTime }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  const streams: number[] = new Array(parallelStreams).fill(0);

  while (remainingProcesses.length > 0) {
    const streamIndex = streams.indexOf(Math.min(...streams));
    const currentTime = streams[streamIndex];
    
    const availableProcesses = remainingProcesses.filter(p => p.arrivalTime <= currentTime);

    if (availableProcesses.length === 0) {
      streams[streamIndex]++;
      continue;
    }

    // Lower priority number = higher priority
    availableProcesses.sort((a, b) => (a.priority || 0) - (b.priority || 0));
    const process = availableProcesses[0];
    const index = remainingProcesses.indexOf(process);

    const startTime = currentTime;
    const endTime = currentTime + process.burstTime;

    process.responseTime = startTime - process.arrivalTime;
    process.completionTime = endTime;
    process.turnaroundTime = process.completionTime - process.arrivalTime;
    process.waitingTime = process.turnaroundTime - process.burstTime;

    ganttChart.push({
      processId: process.id,
      processName: process.name,
      startTime,
      endTime,
      color: process.color
    });

    streams[streamIndex] = endTime;
    completed.push(process);
    remainingProcesses.splice(index, 1);
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}

// GPU Multi-Level Queue Scheduler
export function gpuMLQScheduler(processes: Process[], timeQuantum: number = 2): SchedulerResult {
  // Separate processes into queues based on priority
  const systemQueue = processes.filter(p => (p.priority || 0) <= 1);
  const interactiveQueue = processes.filter(p => (p.priority || 0) > 1 && (p.priority || 0) <= 3);
  const batchQueue = processes.filter(p => (p.priority || 0) > 3);

  // Process system queue with FCFS
  const systemResult = gpuFCFSScheduler(systemQueue, 4);
  
  // Process interactive queue with Round Robin
  const interactiveResult = gpuRoundRobinScheduler(interactiveQueue, timeQuantum, 32);
  
  // Process batch queue with SJF
  const batchResult = gpuSJFScheduler(batchQueue, 4);

  // Combine results
  const allProcesses = [...systemResult.processes, ...interactiveResult.processes, ...batchResult.processes];
  const allGantt = [...systemResult.ganttChart, ...interactiveResult.ganttChart, ...batchResult.ganttChart]
    .sort((a, b) => a.startTime - b.startTime);

  const metrics = calculateMetrics(allProcesses, allGantt);

  return {
    processes: allProcesses,
    ganttChart: allGantt,
    ...metrics
  };
}
