import React, { useState } from 'react';
import { startBenchmark, getBenchmarkStatus, cancelBenchmark } from '../api';
import { Play, Square, Loader } from 'lucide-react';
import { clsx } from 'clsx';

export const BenchmarkRunner: React.FC = () => {
    const [runningJob, setRunningJob] = useState<string | null>(null);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState<string>('idle');
    const [results, setResults] = useState<{ type: string, score: number }[]>([]);

    const runTest = async (type: string) => {
        try {
            setStatus('running');
            setProgress(0);
            const { job_id } = await startBenchmark(type);
            setRunningJob(job_id);
            pollStatus(job_id, type);
        } catch (e) {
            console.error(e);
            setStatus('error');
        }
    };

    const pollStatus = async (jobId: string, type: string) => {
        const interval = setInterval(async () => {
            try {
                const data = await getBenchmarkStatus(jobId);
                setProgress(data.progress);
                if (data.status === 'completed' || data.status === 'cancelled') {
                    clearInterval(interval);
                    setRunningJob(null);
                    setStatus(data.status);
                    if (data.status === 'completed') {
                        setResults(prev => [...prev, { type, score: data.score }]);
                    }
                }
            } catch (e) {
                clearInterval(interval);
                setRunningJob(null);
            }
        }, 500);
    };

    const cancel = async () => {
        if (runningJob) {
            await cancelBenchmark(runningJob);
        }
    };

    return (
        <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-lg mt-6">
            <h3 className="text-xl font-bold text-white mb-4">Benchmarks</h3>

            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                {['cpu_single', 'cpu_multi', 'memory', 'disk'].map(type => (
                    <button
                        key={type}
                        onClick={() => runTest(type)}
                        disabled={!!runningJob}
                        className={clsx(
                            "flex items-center justify-center gap-2 py-3 px-4 rounded-lg font-medium transition-colors",
                            runningJob ? "bg-gray-700 text-gray-500 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-500 text-white"
                        )}
                    >
                        {runningJob ? <Loader className="animate-spin" size={16} /> : <Play size={16} />}
                        {type.toUpperCase().replace('_', ' ')}
                    </button>
                ))}
            </div>

            {runningJob && (
                <div className="mb-6">
                    <div className="flex justify-between text-sm mb-1 text-gray-300">
                        <span>Running Benchmark... ({status})</span>
                        <span>{progress.toFixed(0)}%</span>
                    </div>
                    <div className="w-full bg-gray-700 rounded-full h-2.5">
                        <div className="bg-blue-600 h-2.5 rounded-full transition-all duration-300" style={{ width: `${progress}%` }}></div>
                    </div>
                    <button onClick={cancel} className="mt-4 flex items-center gap-2 text-red-400 hover:text-red-300 text-sm">
                        <Square size={14} /> Stop Benchmark
                    </button>
                </div>
            )}

            {results.length > 0 && (
                <div className="mt-4">
                    <h4 className="text-sm font-medium text-gray-400 mb-2">Results</h4>
                    <div className="space-y-2">
                        {results.map((res, i) => (
                            <div key={i} className="flex justify-between bg-gray-700/50 p-2 rounded">
                                <span className="uppercase text-sm font-bold text-gray-300">{res.type.replace('_', ' ')}</span>
                                <span className="font-mono text-green-400">{res.score.toFixed(0)} pts</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};
