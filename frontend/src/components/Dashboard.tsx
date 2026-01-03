import React, { useEffect, useState } from 'react';
import { getSystemSummary, type SystemSummary } from '../api';
import { InfoCard } from './InfoCard';
import { BenchmarkRunner } from './BenchmarkRunner';
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

export const Dashboard: React.FC = () => {
    const [summary, setSummary] = useState<SystemSummary | null>(null);
    const [history, setHistory] = useState<any[]>([]);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const data = await getSystemSummary();
                setSummary(data);

                setHistory(prev => {
                    const now = new Date().toLocaleTimeString();
                    const newPoint = {
                        time: now,
                        cpu: data.cpu.usage_percent,
                        memory: data.memory.percent
                    };
                    const newHistory = [...prev, newPoint];
                    if (newHistory.length > 20) newHistory.shift();
                    return newHistory;
                });
            } catch (err) {
                console.error(err);
            }
        };

        fetchData();
        const interval = setInterval(fetchData, 2000);
        return () => clearInterval(interval);
    }, []);

    if (!summary) return <div className="flex items-center justify-center h-screen text-white">Loading System Info...</div>;

    return (
        <div className="min-h-screen bg-gray-900 text-white p-8">
            <header className="mb-8">
                <h1 className="text-3xl font-bold tracking-tight">SysBench Dashboard</h1>
                <p className="text-gray-400 mt-2">{summary.os} | {summary.hostname}</p>
            </header>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <InfoCard
                    icon="cpu"
                    title="CPU Usage"
                    value={`${summary.cpu.usage_percent}%`}
                    subValue={`${summary.cpu.count_physical} Cores / ${summary.cpu.count_logical} Threads`}
                />
                <InfoCard
                    icon="memory"
                    title="Memory Usage"
                    value={`${summary.memory.percent}%`}
                    subValue={`${(summary.memory.used / 1024 ** 3).toFixed(1)} GB / ${(summary.memory.total / 1024 ** 3).toFixed(1)} GB`}
                />
                <InfoCard
                    icon="disk"
                    title="Disk Usage"
                    value={`${summary.disks[0]?.percent || 0}%`}
                    subValue={`${(summary.disks[0]?.free / 1024 ** 3).toFixed(0)} GB Free`}
                />
                <InfoCard
                    icon="network"
                    title="Network"
                    value={summary.networks[0]?.interface || "N/A"}
                    subValue={summary.networks[0]?.address || "Disconnected"}
                />
            </div>

            <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-lg h-96">
                <h3 className="text-lg font-medium mb-4">Real-time Performance</h3>
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={history}>
                        <XAxis dataKey="time" stroke="#6b7280" />
                        <YAxis stroke="#6b7280" />
                        <Tooltip contentStyle={{ backgroundColor: '#1f2937', borderColor: '#374151' }} />
                        <Line type="monotone" dataKey="cpu" stroke="#3b82f6" strokeWidth={2} dot={false} name="CPU %" />
                        <Line type="monotone" dataKey="memory" stroke="#10b981" strokeWidth={2} dot={false} name="RAM %" />
                    </LineChart>
                </ResponsiveContainer>
            </div>

            <BenchmarkRunner />
        </div>
    );
};
