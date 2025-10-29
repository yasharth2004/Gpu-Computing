import { SchedulerResult, ProcessorType } from '../types/scheduler';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar } from 'recharts';
import { motion } from 'framer-motion';

interface Props {
  results: Map<string, SchedulerResult>;
  processorType: ProcessorType;
}

export default function ComparisonCharts({ results, processorType }: Props) {
  const comparisonData = Array.from(results.entries()).map(([name, result]) => ({
    name,
    avgWaitingTime: parseFloat(result.avgWaitingTime.toFixed(2)),
    avgTurnaroundTime: parseFloat(result.avgTurnaroundTime.toFixed(2)),
    avgResponseTime: parseFloat(result.avgResponseTime.toFixed(2)),
    utilization: parseFloat(result.cpuUtilization.toFixed(2)),
    throughput: parseFloat((result.throughput * 100).toFixed(2))
  }));

  const radarData = Array.from(results.entries()).map(([name, result]) => ({
    algorithm: name,
    'Waiting Time': 100 - Math.min(100, result.avgWaitingTime * 5),
    'Turnaround Time': 100 - Math.min(100, result.avgTurnaroundTime * 3),
    'Response Time': 100 - Math.min(100, result.avgResponseTime * 5),
    'Utilization': result.cpuUtilization,
    'Throughput': Math.min(100, result.throughput * 1000)
  }));

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-slate-800/50 backdrop-blur-md rounded-xl p-6 border border-slate-700/50 shadow-xl"
    >
      <h2 className="text-2xl font-bold text-white mb-6">Algorithm Comparison</h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Bar Chart - Average Times */}
        <div className="bg-slate-700/30 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-4">Average Times Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={comparisonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
              <XAxis dataKey="name" stroke="#94a3b8" angle={-45} textAnchor="end" height={80} />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                  color: '#fff'
                }}
              />
              <Legend />
              <Bar dataKey="avgWaitingTime" fill="#3b82f6" name="Waiting Time" />
              <Bar dataKey="avgTurnaroundTime" fill="#8b5cf6" name="Turnaround Time" />
              <Bar dataKey="avgResponseTime" fill="#f59e0b" name="Response Time" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Line Chart - Utilization & Throughput */}
        <div className="bg-slate-700/30 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-white mb-4">Performance Metrics</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={comparisonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
              <XAxis dataKey="name" stroke="#94a3b8" angle={-45} textAnchor="end" height={80} />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                  color: '#fff'
                }}
              />
              <Legend />
              <Line
                type="monotone"
                dataKey="utilization"
                stroke="#10b981"
                strokeWidth={3}
                name={`${processorType} Utilization (%)`}
                dot={{ fill: '#10b981', r: 5 }}
              />
              <Line
                type="monotone"
                dataKey="throughput"
                stroke="#ec4899"
                strokeWidth={3}
                name="Throughput (x100)"
                dot={{ fill: '#ec4899', r: 5 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Radar Chart - Overall Performance */}
        <div className="bg-slate-700/30 rounded-lg p-4 lg:col-span-2">
          <h3 className="text-lg font-semibold text-white mb-4">Overall Performance Radar (Higher is Better)</h3>
          <ResponsiveContainer width="100%" height={400}>
            <RadarChart data={radarData[0] ? [radarData[0]] : []}>
              <PolarGrid stroke="#475569" />
              <PolarAngleAxis dataKey="subject" stroke="#94a3b8" />
              <PolarRadiusAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1e293b',
                  border: '1px solid #475569',
                  borderRadius: '8px',
                  color: '#fff'
                }}
              />
              {radarData.map((data, index) => (
                <Radar
                  key={data.algorithm}
                  name={data.algorithm}
                  dataKey={(key) => data[key as keyof typeof data]}
                  stroke={['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899', '#14b8a6'][index % 6]}
                  fill={['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899', '#14b8a6'][index % 6]}
                  fillOpacity={0.3}
                />
              ))}
            </RadarChart>
          </ResponsiveContainer>
        </div>

        {/* Best Algorithm Summary */}
        <div className="lg:col-span-2 bg-gradient-to-r from-purple-500/20 to-pink-500/20 rounded-lg p-6 border border-purple-500/30">
          <h3 className="text-lg font-semibold text-white mb-4">Recommendations</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {(() => {
              const bestWaiting = comparisonData.reduce((min, item) =>
                item.avgWaitingTime < min.avgWaitingTime ? item : min
              );
              const bestTurnaround = comparisonData.reduce((min, item) =>
                item.avgTurnaroundTime < min.avgTurnaroundTime ? item : min
              );
              const bestUtilization = comparisonData.reduce((max, item) =>
                item.utilization > max.utilization ? item : max
              );

              return (
                <>
                  <div className="bg-slate-800/50 rounded-lg p-4">
                    <p className="text-sm text-slate-400 mb-1">Best Waiting Time</p>
                    <p className="text-xl font-bold text-blue-400">{bestWaiting.name}</p>
                    <p className="text-sm text-slate-300">{bestWaiting.avgWaitingTime} ms</p>
                  </div>
                  <div className="bg-slate-800/50 rounded-lg p-4">
                    <p className="text-sm text-slate-400 mb-1">Best Turnaround Time</p>
                    <p className="text-xl font-bold text-purple-400">{bestTurnaround.name}</p>
                    <p className="text-sm text-slate-300">{bestTurnaround.avgTurnaroundTime} ms</p>
                  </div>
                  <div className="bg-slate-800/50 rounded-lg p-4">
                    <p className="text-sm text-slate-400 mb-1">Best Utilization</p>
                    <p className="text-xl font-bold text-green-400">{bestUtilization.name}</p>
                    <p className="text-sm text-slate-300">{bestUtilization.utilization}%</p>
                  </div>
                </>
              );
            })()}
          </div>
        </div>
      </div>
    </motion.div>
  );
}
