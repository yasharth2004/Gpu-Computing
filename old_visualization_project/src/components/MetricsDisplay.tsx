import { SchedulerResult, ProcessorType } from '../types/scheduler';
import { TrendingUp, Clock, Zap, Activity, Target } from 'lucide-react';
import { motion } from 'framer-motion';

interface Props {
  result: SchedulerResult;
  processorType: ProcessorType;
}

export default function MetricsDisplay({ result, processorType }: Props) {
  const metrics = [
    {
      icon: Clock,
      label: 'Avg Waiting Time',
      value: result.avgWaitingTime.toFixed(2),
      unit: 'ms',
      color: 'from-blue-500 to-cyan-500',
      bgColor: 'bg-blue-500/20'
    },
    {
      icon: TrendingUp,
      label: 'Avg Turnaround Time',
      value: result.avgTurnaroundTime.toFixed(2),
      unit: 'ms',
      color: 'from-purple-500 to-pink-500',
      bgColor: 'bg-purple-500/20'
    },
    {
      icon: Zap,
      label: 'Avg Response Time',
      value: result.avgResponseTime.toFixed(2),
      unit: 'ms',
      color: 'from-yellow-500 to-orange-500',
      bgColor: 'bg-yellow-500/20'
    },
    {
      icon: Activity,
      label: `${processorType} Utilization`,
      value: result.cpuUtilization.toFixed(2),
      unit: '%',
      color: 'from-green-500 to-emerald-500',
      bgColor: 'bg-green-500/20'
    },
    {
      icon: Target,
      label: 'Throughput',
      value: result.throughput.toFixed(3),
      unit: 'proc/ms',
      color: 'from-red-500 to-pink-500',
      bgColor: 'bg-red-500/20'
    }
  ];

  return (
    <div className="bg-slate-800/50 backdrop-blur-md rounded-xl p-6 border border-slate-700/50 shadow-xl">
      <h2 className="text-2xl font-bold text-white mb-6">Performance Metrics</h2>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        {metrics.map((metric, index) => (
          <motion.div
            key={metric.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`p-4 rounded-xl border border-slate-700/50 ${metric.bgColor} hover:scale-105 transition-transform duration-200`}
          >
            <div className="flex items-center justify-between mb-2">
              <metric.icon className={`w-5 h-5 bg-gradient-to-r ${metric.color} bg-clip-text text-transparent`} />
            </div>
            <div className={`text-2xl font-bold bg-gradient-to-r ${metric.color} bg-clip-text text-transparent mb-1`}>
              {metric.value}
              <span className="text-sm ml-1">{metric.unit}</span>
            </div>
            <div className="text-xs text-slate-400">{metric.label}</div>
          </motion.div>
        ))}
      </div>

      {/* Process Table */}
      <div className="mt-6 overflow-x-auto">
        <h3 className="text-lg font-semibold text-white mb-3">Process Details</h3>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-700">
              <th className="text-left py-3 px-4 text-slate-300 font-semibold">Process</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Arrival</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Burst</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Completion</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Turnaround</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Waiting</th>
              <th className="text-center py-3 px-4 text-slate-300 font-semibold">Response</th>
            </tr>
          </thead>
          <tbody>
            {result.processes.map((process, index) => (
              <motion.tr
                key={process.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: index * 0.05 }}
                className="border-b border-slate-700/50 hover:bg-slate-700/20 transition-colors"
              >
                <td className="py-3 px-4">
                  <div className="flex items-center gap-2">
                    <div
                      className="w-3 h-3 rounded-full"
                      style={{ backgroundColor: process.color }}
                    />
                    <span className="text-white font-medium">{process.name}</span>
                  </div>
                </td>
                <td className="text-center py-3 px-4 text-slate-300">{process.arrivalTime}</td>
                <td className="text-center py-3 px-4 text-slate-300">{process.burstTime}</td>
                <td className="text-center py-3 px-4 text-slate-300">{process.completionTime || '-'}</td>
                <td className="text-center py-3 px-4 text-green-400 font-semibold">
                  {process.turnaroundTime?.toFixed(1) || '-'}
                </td>
                <td className="text-center py-3 px-4 text-blue-400 font-semibold">
                  {process.waitingTime?.toFixed(1) || '-'}
                </td>
                <td className="text-center py-3 px-4 text-purple-400 font-semibold">
                  {process.responseTime?.toFixed(1) || '-'}
                </td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
