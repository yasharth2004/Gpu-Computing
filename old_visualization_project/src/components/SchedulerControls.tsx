import { Process, SchedulerAlgorithm, ProcessorType, SchedulerResult } from '../types/scheduler';
import { Play, BarChart3 } from 'lucide-react';
import {
  fcfsScheduler,
  sjfScheduler,
  srtfScheduler,
  roundRobinScheduler,
  priorityScheduler,
  preemptivePriorityScheduler
} from '../schedulers/cpuSchedulers';
import {
  gpuFCFSScheduler,
  gpuSJFScheduler,
  gpuRoundRobinScheduler,
  gpuPriorityScheduler,
  gpuMLQScheduler
} from '../schedulers/gpuSchedulers';

interface Props {
  algorithm: SchedulerAlgorithm;
  processorType: ProcessorType;
  timeQuantum: number;
  processes: Process[];
  onAlgorithmChange: (algorithm: SchedulerAlgorithm) => void;
  onProcessorTypeChange: (type: ProcessorType) => void;
  onTimeQuantumChange: (quantum: number) => void;
  onResultChange: (result: SchedulerResult | null) => void;
  onComparisonResultsChange: (results: Map<string, SchedulerResult>) => void;
  isAnimating: boolean;
  onAnimatingChange: (animating: boolean) => void;
}

export default function SchedulerControls({
  algorithm,
  processorType,
  timeQuantum,
  processes,
  onAlgorithmChange,
  onProcessorTypeChange,
  onTimeQuantumChange,
  onResultChange,
  onComparisonResultsChange,
  onAnimatingChange
}: Props) {
  
  const runScheduler = () => {
    if (processes.length === 0) return;

    let result: SchedulerResult;

    if (processorType === 'CPU') {
      switch (algorithm) {
        case 'FCFS':
          result = fcfsScheduler(processes);
          break;
        case 'SJF':
          result = sjfScheduler(processes);
          break;
        case 'SRTF':
          result = srtfScheduler(processes);
          break;
        case 'RoundRobin':
          result = roundRobinScheduler(processes, timeQuantum);
          break;
        case 'Priority':
          result = priorityScheduler(processes);
          break;
        case 'PreemptivePriority':
          result = preemptivePriorityScheduler(processes);
          break;
        default:
          result = fcfsScheduler(processes);
      }
    } else {
      switch (algorithm) {
        case 'FCFS':
          result = gpuFCFSScheduler(processes, 4);
          break;
        case 'SJF':
          result = gpuSJFScheduler(processes, 4);
          break;
        case 'RoundRobin':
          result = gpuRoundRobinScheduler(processes, timeQuantum, 32);
          break;
        case 'Priority':
          result = gpuPriorityScheduler(processes, 4);
          break;
        case 'MLQ':
          result = gpuMLQScheduler(processes, timeQuantum);
          break;
        default:
          result = gpuFCFSScheduler(processes, 4);
      }
    }

    onResultChange(result);
    onAnimatingChange(true);
    setTimeout(() => onAnimatingChange(false), 2000);
  };

  const compareAlgorithms = () => {
    if (processes.length === 0) return;

    const results = new Map<string, SchedulerResult>();

    if (processorType === 'CPU') {
      results.set('FCFS', fcfsScheduler(processes));
      results.set('SJF', sjfScheduler(processes));
      results.set('SRTF', srtfScheduler(processes));
      results.set('Round Robin', roundRobinScheduler(processes, timeQuantum));
      results.set('Priority', priorityScheduler(processes));
      results.set('Preemptive Priority', preemptivePriorityScheduler(processes));
    } else {
      results.set('GPU FCFS', gpuFCFSScheduler(processes, 4));
      results.set('GPU SJF', gpuSJFScheduler(processes, 4));
      results.set('GPU RR', gpuRoundRobinScheduler(processes, timeQuantum, 32));
      results.set('GPU Priority', gpuPriorityScheduler(processes, 4));
      results.set('GPU MLQ', gpuMLQScheduler(processes, timeQuantum));
    }

    onComparisonResultsChange(results);
  };

  const cpuAlgorithms: SchedulerAlgorithm[] = ['FCFS', 'SJF', 'SRTF', 'RoundRobin', 'Priority', 'PreemptivePriority'];
  const gpuAlgorithms: SchedulerAlgorithm[] = ['FCFS', 'SJF', 'RoundRobin', 'Priority', 'MLQ'];

  const availableAlgorithms = processorType === 'CPU' ? cpuAlgorithms : gpuAlgorithms;

  return (
    <div className="bg-slate-800/50 backdrop-blur-md rounded-xl p-6 border border-slate-700/50 shadow-xl">
      <h2 className="text-2xl font-bold text-white mb-6">Scheduler Configuration</h2>

      <div className="space-y-6">
        {/* Processor Type */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Processor Type
          </label>
          <div className="flex gap-3">
            <button
              onClick={() => onProcessorTypeChange('CPU')}
              className={`flex-1 px-4 py-3 rounded-lg font-medium transition-all duration-200 ${
                processorType === 'CPU'
                  ? 'bg-gradient-to-r from-red-500 to-orange-500 text-white shadow-lg scale-105'
                  : 'bg-slate-700/50 text-slate-300 hover:bg-slate-700'
              }`}
            >
              CPU Scheduler
            </button>
            <button
              onClick={() => onProcessorTypeChange('GPU')}
              className={`flex-1 px-4 py-3 rounded-lg font-medium transition-all duration-200 ${
                processorType === 'GPU'
                  ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white shadow-lg scale-105'
                  : 'bg-slate-700/50 text-slate-300 hover:bg-slate-700'
              }`}
            >
              GPU Scheduler
            </button>
          </div>
        </div>

        {/* Algorithm Selection */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Scheduling Algorithm
          </label>
          <select
            value={algorithm}
            onChange={(e) => onAlgorithmChange(e.target.value as SchedulerAlgorithm)}
            className="w-full px-4 py-3 bg-slate-700/50 border border-slate-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
          >
            {availableAlgorithms.map((alg) => (
              <option key={alg} value={alg}>
                {alg === 'FCFS' && 'First Come First Serve'}
                {alg === 'SJF' && 'Shortest Job First'}
                {alg === 'SRTF' && 'Shortest Remaining Time First'}
                {alg === 'RoundRobin' && 'Round Robin'}
                {alg === 'Priority' && 'Priority Scheduling'}
                {alg === 'PreemptivePriority' && 'Preemptive Priority'}
                {alg === 'MLQ' && 'Multi-Level Queue'}
                {alg === 'MLFQ' && 'Multi-Level Feedback Queue'}
              </option>
            ))}
          </select>
        </div>

        {/* Time Quantum (for Round Robin) */}
        {(algorithm === 'RoundRobin' || algorithm === 'MLQ' || algorithm === 'MLFQ') && (
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Time Quantum: {timeQuantum}
            </label>
            <input
              type="range"
              min="1"
              max="10"
              value={timeQuantum}
              onChange={(e) => onTimeQuantumChange(parseInt(e.target.value))}
              className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer slider"
            />
          </div>
        )}

        {/* Action Buttons */}
        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={runScheduler}
            disabled={processes.length === 0}
            className="flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-green-500 to-emerald-500 text-white rounded-lg hover:from-green-600 hover:to-emerald-600 transition-all duration-200 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
          >
            <Play className="w-5 h-5" />
            Run Scheduler
          </button>
          <button
            onClick={compareAlgorithms}
            disabled={processes.length === 0}
            className="flex items-center justify-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-500 to-cyan-500 text-white rounded-lg hover:from-blue-600 hover:to-cyan-600 transition-all duration-200 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
          >
            <BarChart3 className="w-5 h-5" />
            Compare All
          </button>
        </div>

        {/* Algorithm Info */}
        <div className="p-4 bg-slate-700/30 rounded-lg border border-slate-600/30">
          <h3 className="text-sm font-semibold text-purple-300 mb-2">Algorithm Info</h3>
          <p className="text-sm text-slate-300">
            {algorithm === 'FCFS' && 'Processes are executed in the order they arrive. Simple but can cause convoy effect.'}
            {algorithm === 'SJF' && 'Shortest job is executed first. Minimizes average waiting time but can cause starvation.'}
            {algorithm === 'SRTF' && 'Preemptive version of SJF. Process with shortest remaining time is executed.'}
            {algorithm === 'RoundRobin' && 'Each process gets equal time quantum. Fair but may have higher turnaround time.'}
            {algorithm === 'Priority' && 'Processes with higher priority are executed first. Can cause starvation of low priority.'}
            {algorithm === 'PreemptivePriority' && 'Higher priority process can preempt lower priority. More responsive.'}
            {algorithm === 'MLQ' && 'Multiple queues with different priorities. GPU optimized with parallel streams.'}
          </p>
        </div>
      </div>
    </div>
  );
}
