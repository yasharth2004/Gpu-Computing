import { useState } from 'react';
import { Process } from '../types/scheduler';
import { Plus, Trash2, Sparkles } from 'lucide-react';

interface Props {
  processes: Process[];
  onProcessesChange: (processes: Process[]) => void;
}

const COLORS = [
  '#8B5CF6', '#EC4899', '#F59E0B', '#10B981', '#3B82F6',
  '#6366F1', '#14B8A6', '#F43F5E', '#8B5CF6', '#A855F7'
];

export default function ProcessInput({ processes, onProcessesChange }: Props) {
  const [name, setName] = useState('');
  const [arrivalTime, setArrivalTime] = useState('0');
  const [burstTime, setBurstTime] = useState('');
  const [priority, setPriority] = useState('1');

  const addProcess = () => {
    if (!name || !burstTime) return;

    const newProcess: Process = {
      id: `P${processes.length + 1}`,
      name: name || `Process ${processes.length + 1}`,
      arrivalTime: parseInt(arrivalTime) || 0,
      burstTime: parseInt(burstTime) || 1,
      priority: parseInt(priority) || 1,
      remainingTime: parseInt(burstTime) || 1,
      color: COLORS[processes.length % COLORS.length]
    };

    onProcessesChange([...processes, newProcess]);
    setName('');
    setBurstTime('');
    setArrivalTime('0');
    setPriority('1');
  };

  const removeProcess = (id: string) => {
    onProcessesChange(processes.filter(p => p.id !== id));
  };

  const generateRandomProcesses = () => {
    const count = Math.floor(Math.random() * 5) + 5;
    const randomProcesses: Process[] = [];

    for (let i = 0; i < count; i++) {
      randomProcesses.push({
        id: `P${i + 1}`,
        name: `Process ${i + 1}`,
        arrivalTime: Math.floor(Math.random() * 10),
        burstTime: Math.floor(Math.random() * 15) + 1,
        priority: Math.floor(Math.random() * 5) + 1,
        remainingTime: 0,
        color: COLORS[i % COLORS.length]
      });
    }

    onProcessesChange(randomProcesses);
  };

  return (
    <div className="bg-slate-800/50 backdrop-blur-md rounded-xl p-6 border border-slate-700/50 shadow-xl">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-white">Add Processes</h2>
        <button
          onClick={generateRandomProcesses}
          className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-lg hover:from-purple-600 hover:to-pink-600 transition-all duration-200 transform hover:scale-105"
        >
          <Sparkles className="w-4 h-4" />
          Random
        </button>
      </div>

      <div className="space-y-4 mb-6">
        <input
          type="text"
          placeholder="Process Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="w-full px-4 py-2 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
        />
        
        <div className="grid grid-cols-3 gap-3">
          <input
            type="number"
            placeholder="Arrival"
            value={arrivalTime}
            onChange={(e) => setArrivalTime(e.target.value)}
            className="px-4 py-2 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
          <input
            type="number"
            placeholder="Burst"
            value={burstTime}
            onChange={(e) => setBurstTime(e.target.value)}
            className="px-4 py-2 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
          <input
            type="number"
            placeholder="Priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
            className="px-4 py-2 bg-slate-700/50 border border-slate-600 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-purple-500"
          />
        </div>

        <button
          onClick={addProcess}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-gradient-to-r from-green-500 to-emerald-500 text-white rounded-lg hover:from-green-600 hover:to-emerald-600 transition-all duration-200 transform hover:scale-105"
        >
          <Plus className="w-5 h-5" />
          Add Process
        </button>
      </div>

      <div className="space-y-2 max-h-96 overflow-y-auto scrollbar-hide">
        {processes.map((process) => (
          <div
            key={process.id}
            className="flex items-center justify-between p-3 bg-slate-700/30 rounded-lg border border-slate-600/30 hover:border-purple-500/50 transition-all duration-200"
          >
            <div className="flex items-center gap-3">
              <div
                className="w-4 h-4 rounded-full"
                style={{ backgroundColor: process.color }}
              />
              <div>
                <p className="text-white font-medium">{process.name}</p>
                <p className="text-slate-400 text-sm">
                  A: {process.arrivalTime} | B: {process.burstTime} | P: {process.priority}
                </p>
              </div>
            </div>
            <button
              onClick={() => removeProcess(process.id)}
              className="p-2 text-red-400 hover:bg-red-500/20 rounded-lg transition-all duration-200"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        ))}
      </div>

      {processes.length === 0 && (
        <div className="text-center py-8 text-slate-400">
          <p>No processes added yet.</p>
          <p className="text-sm">Add processes manually or generate random ones!</p>
        </div>
      )}
    </div>
  );
}
