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

// First Come First Serve (FCFS)
export function fcfsScheduler(processes: Process[]): SchedulerResult {
  const sortedProcesses = [...processes].sort((a, b) => a.arrivalTime - b.arrivalTime);
  const ganttChart: GanttItem[] = [];
  let currentTime = 0;

  sortedProcesses.forEach(process => {
    if (currentTime < process.arrivalTime) {
      currentTime = process.arrivalTime;
    }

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

    currentTime = endTime;
  });

  const metrics = calculateMetrics(sortedProcesses, ganttChart);

  return {
    processes: sortedProcesses,
    ganttChart,
    ...metrics
  };
}

// Shortest Job First (SJF) - Non-preemptive
export function sjfScheduler(processes: Process[]): SchedulerResult {
  const remainingProcesses = [...processes].map(p => ({ ...p, remainingTime: p.burstTime }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;

  while (remainingProcesses.length > 0) {
    const availableProcesses = remainingProcesses.filter(p => p.arrivalTime <= currentTime);

    if (availableProcesses.length === 0) {
      currentTime++;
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

    currentTime = endTime;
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

// Shortest Remaining Time First (SRTF) - Preemptive SJF
export function srtfScheduler(processes: Process[]): SchedulerResult {
  const processList = [...processes].map(p => ({ 
    ...p, 
    remainingTime: p.burstTime,
    firstResponse: false 
  }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;
  let lastProcess: string | null = null;

  const maxTime = Math.max(...processList.map(p => p.arrivalTime + p.burstTime)) + 100;

  while (completed.length < processes.length && currentTime < maxTime) {
    const availableProcesses = processList.filter(
      p => p.arrivalTime <= currentTime && p.remainingTime > 0
    );

    if (availableProcesses.length === 0) {
      currentTime++;
      continue;
    }

    availableProcesses.sort((a, b) => a.remainingTime - b.remainingTime);
    const process = availableProcesses[0];

    if (!process.firstResponse) {
      process.responseTime = currentTime - process.arrivalTime;
      process.firstResponse = true;
    }

    if (lastProcess !== process.id) {
      ganttChart.push({
        processId: process.id,
        processName: process.name,
        startTime: currentTime,
        endTime: currentTime + 1,
        color: process.color
      });
      lastProcess = process.id;
    } else {
      ganttChart[ganttChart.length - 1].endTime++;
    }

    process.remainingTime--;
    currentTime++;

    if (process.remainingTime === 0) {
      process.completionTime = currentTime;
      process.turnaroundTime = process.completionTime - process.arrivalTime;
      process.waitingTime = process.turnaroundTime - process.burstTime;
      completed.push(process);
    }
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}

// Round Robin
export function roundRobinScheduler(processes: Process[], timeQuantum: number = 2): SchedulerResult {
  const queue = [...processes].sort((a, b) => a.arrivalTime - b.arrivalTime).map(p => ({
    ...p,
    remainingTime: p.burstTime,
    firstResponse: false
  }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;
  const readyQueue: typeof queue = [];

  while (queue.length > 0 || readyQueue.length > 0) {
    // Add arrived processes to ready queue
    while (queue.length > 0 && queue[0].arrivalTime <= currentTime) {
      readyQueue.push(queue.shift()!);
    }

    if (readyQueue.length === 0) {
      currentTime++;
      continue;
    }

    const process = readyQueue.shift()!;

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
    currentTime = endTime;

    // Add newly arrived processes
    while (queue.length > 0 && queue[0].arrivalTime <= currentTime) {
      readyQueue.push(queue.shift()!);
    }

    if (process.remainingTime > 0) {
      readyQueue.push(process);
    } else {
      process.completionTime = currentTime;
      process.turnaroundTime = process.completionTime - process.arrivalTime;
      process.waitingTime = process.turnaroundTime - process.burstTime;
      completed.push(process);
    }
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}

// Priority Scheduling - Non-preemptive
export function priorityScheduler(processes: Process[]): SchedulerResult {
  const remainingProcesses = [...processes].map(p => ({ ...p, remainingTime: p.burstTime }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;

  while (remainingProcesses.length > 0) {
    const availableProcesses = remainingProcesses.filter(p => p.arrivalTime <= currentTime);

    if (availableProcesses.length === 0) {
      currentTime++;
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

    currentTime = endTime;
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

// Preemptive Priority Scheduling
export function preemptivePriorityScheduler(processes: Process[]): SchedulerResult {
  const processList = [...processes].map(p => ({ 
    ...p, 
    remainingTime: p.burstTime,
    firstResponse: false 
  }));
  const ganttChart: GanttItem[] = [];
  const completed: Process[] = [];
  let currentTime = 0;
  let lastProcess: string | null = null;

  const maxTime = Math.max(...processList.map(p => p.arrivalTime + p.burstTime)) + 100;

  while (completed.length < processes.length && currentTime < maxTime) {
    const availableProcesses = processList.filter(
      p => p.arrivalTime <= currentTime && p.remainingTime > 0
    );

    if (availableProcesses.length === 0) {
      currentTime++;
      continue;
    }

    availableProcesses.sort((a, b) => (a.priority || 0) - (b.priority || 0));
    const process = availableProcesses[0];

    if (!process.firstResponse) {
      process.responseTime = currentTime - process.arrivalTime;
      process.firstResponse = true;
    }

    if (lastProcess !== process.id) {
      ganttChart.push({
        processId: process.id,
        processName: process.name,
        startTime: currentTime,
        endTime: currentTime + 1,
        color: process.color
      });
      lastProcess = process.id;
    } else {
      ganttChart[ganttChart.length - 1].endTime++;
    }

    process.remainingTime--;
    currentTime++;

    if (process.remainingTime === 0) {
      process.completionTime = currentTime;
      process.turnaroundTime = process.completionTime - process.arrivalTime;
      process.waitingTime = process.turnaroundTime - process.burstTime;
      completed.push(process);
    }
  }

  const metrics = calculateMetrics(completed, ganttChart);

  return {
    processes: completed,
    ganttChart,
    ...metrics
  };
}
