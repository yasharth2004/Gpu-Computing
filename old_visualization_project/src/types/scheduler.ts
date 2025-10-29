// Types for processes and scheduling
export interface Process {
  id: string;
  name: string;
  arrivalTime: number;
  burstTime: number;
  priority?: number;
  remainingTime: number;
  completionTime?: number;
  turnaroundTime?: number;
  waitingTime?: number;
  responseTime?: number;
  color: string;
}

export interface SchedulerResult {
  processes: Process[];
  ganttChart: GanttItem[];
  avgWaitingTime: number;
  avgTurnaroundTime: number;
  avgResponseTime: number;
  cpuUtilization: number;
  throughput: number;
}

export interface GanttItem {
  processId: string;
  processName: string;
  startTime: number;
  endTime: number;
  color: string;
}

export type SchedulerAlgorithm = 
  | 'FCFS' 
  | 'SJF' 
  | 'SRTF' 
  | 'RoundRobin' 
  | 'Priority' 
  | 'PreemptivePriority'
  | 'MLQ'
  | 'MLFQ';

export type ProcessorType = 'CPU' | 'GPU';

export interface SimulationConfig {
  algorithm: SchedulerAlgorithm;
  processorType: ProcessorType;
  timeQuantum?: number;
  numberOfQueues?: number;
}
