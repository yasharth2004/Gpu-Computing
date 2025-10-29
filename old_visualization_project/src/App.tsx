import { useState } from 'react';
import { Process, SchedulerAlgorithm, ProcessorType, SchedulerResult } from './types/scheduler';
import ProcessInput from './components/ProcessInput';
import SchedulerControls from './components/SchedulerControls';
import GanttChart from './components/GanttChart';
import MetricsDisplay from './components/MetricsDisplay';
import ComparisonCharts from './components/ComparisonCharts';
import { Cpu, Zap } from 'lucide-react';

function App() {
  const [processes, setProcesses] = useState<Process[]>([]);
  const [algorithm, setAlgorithm] = useState<SchedulerAlgorithm>('FCFS');
  const [processorType, setProcessorType] = useState<ProcessorType>('CPU');
  const [timeQuantum, setTimeQuantum] = useState(2);
  const [result, setResult] = useState<SchedulerResult | null>(null);
  const [comparisonResults, setComparisonResults] = useState<Map<string, SchedulerResult>>(new Map());
  const [isAnimating, setIsAnimating] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-slate-800/50 backdrop-blur-md border-b border-slate-700/50 sticky top-0 z-50">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <Zap className="w-8 h-8 text-purple-400" />
                <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">
                  GPU/CPU Scheduler Visualizer
                </h1>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className={`flex items-center gap-2 px-4 py-2 rounded-lg ${
                processorType === 'GPU' ? 'bg-purple-500/20 text-purple-300' : 'bg-red-500/20 text-red-300'
              }`}>
                <Cpu className="w-5 h-5" />
                <span className="font-semibold">{processorType} Mode</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Process Input */}
          <div className="lg:col-span-1">
            <ProcessInput
              processes={processes}
              onProcessesChange={setProcesses}
            />
          </div>

          {/* Scheduler Controls */}
          <div className="lg:col-span-2">
            <SchedulerControls
              algorithm={algorithm}
              processorType={processorType}
              timeQuantum={timeQuantum}
              processes={processes}
              onAlgorithmChange={setAlgorithm}
              onProcessorTypeChange={setProcessorType}
              onTimeQuantumChange={setTimeQuantum}
              onResultChange={setResult}
              onComparisonResultsChange={setComparisonResults}
              isAnimating={isAnimating}
              onAnimatingChange={setIsAnimating}
            />
          </div>
        </div>

        {/* Visualization */}
        {result && (
          <div className="space-y-6">
            <GanttChart
              ganttChart={result.ganttChart}
              processes={result.processes}
              isAnimating={isAnimating}
            />

            <MetricsDisplay result={result} processorType={processorType} />

            {comparisonResults.size > 0 && (
              <ComparisonCharts
                results={comparisonResults}
                processorType={processorType}
              />
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-slate-800/30 backdrop-blur-md border-t border-slate-700/50 mt-12">
        <div className="container mx-auto px-6 py-4">
          <p className="text-center text-slate-400 text-sm">
            GPU/CPU Scheduler Visualizer - Real-time Scheduling Algorithm Comparison
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
