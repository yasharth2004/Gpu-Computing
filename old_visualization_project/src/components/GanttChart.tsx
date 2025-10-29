import { GanttItem, Process } from '../types/scheduler';
import { motion } from 'framer-motion';
import { Clock } from 'lucide-react';

interface Props {
  ganttChart: GanttItem[];
  processes: Process[];
  isAnimating: boolean;
}

export default function GanttChart({ ganttChart, processes, isAnimating }: Props) {
  const maxTime = Math.max(...ganttChart.map(g => g.endTime));
  const scale = Math.min(40, 800 / maxTime);

  return (
    <div className="bg-slate-800/50 backdrop-blur-md rounded-xl p-6 border border-slate-700/50 shadow-xl">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white flex items-center gap-2">
          <Clock className="w-6 h-6 text-purple-400" />
          Gantt Chart - Timeline Visualization
        </h2>
        <div className="text-sm text-slate-400">
          Total Time: <span className="text-white font-semibold">{maxTime}</span> units
        </div>
      </div>

      <div className="relative overflow-x-auto pb-4">
        {/* Time scale */}
        <div className="flex mb-2" style={{ paddingLeft: '120px' }}>
          {Array.from({ length: maxTime + 1 }, (_, i) => i).map((time) => (
            <div
              key={time}
              className="text-xs text-slate-400 text-center"
              style={{ width: `${scale}px` }}
            >
              {time}
            </div>
          ))}
        </div>

        {/* Gantt bars */}
        <div className="space-y-3">
          {ganttChart.map((item, index) => {
            return (
              <motion.div
                key={`${item.processId}-${index}`}
                initial={isAnimating ? { opacity: 0, x: -20 } : {}}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="flex items-center gap-4"
              >
                <div className="w-24 text-sm font-medium text-white truncate">
                  {item.processName}
                </div>
                
                <div className="flex-1 relative h-12">
                  <div
                    className="absolute h-full rounded-lg shadow-lg border-2 border-white/20 flex items-center justify-center font-semibold text-white text-sm hover:scale-105 transition-transform duration-200 cursor-pointer"
                    style={{
                      left: `${item.startTime * scale}px`,
                      width: `${(item.endTime - item.startTime) * scale}px`,
                      backgroundColor: item.color,
                      minWidth: '30px'
                    }}
                    title={`${item.processName}: ${item.startTime} - ${item.endTime}`}
                  >
                    {item.endTime - item.startTime > 0 && (
                      <span className="drop-shadow-lg">
                        {item.startTime}-{item.endTime}
                      </span>
                    )}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </div>

        {/* Process Legend */}
        <div className="mt-8 pt-6 border-t border-slate-700">
          <h3 className="text-sm font-semibold text-slate-300 mb-3">Process Details</h3>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
            {processes.map((process) => (
              <div
                key={process.id}
                className="flex items-center gap-2 p-2 bg-slate-700/30 rounded-lg"
              >
                <div
                  className="w-4 h-4 rounded-full flex-shrink-0"
                  style={{ backgroundColor: process.color }}
                />
                <div className="min-w-0">
                  <p className="text-xs font-medium text-white truncate">{process.name}</p>
                  <p className="text-xs text-slate-400">
                    Wait: {process.waitingTime?.toFixed(1)}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
