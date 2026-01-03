import axios from 'axios';

const API_URL = 'http://localhost:8000/api';

export const api = axios.create({
    baseURL: API_URL,
});

export interface SystemSummary {
    os: string;
    hostname: string;
    kernel: string;
    uptime_seconds: number;
    cpu: any;
    memory: any;
    disks: any[];
    gpus: any[];
    networks: any[];
}

export const getSystemSummary = async () => {
    const response = await api.get<SystemSummary>('/system/summary');
    return response.data;
};

export const startBenchmark = async (type: string, duration: number = 10) => {
    const response = await api.post<{ job_id: string }>('/benchmark/run', { type, duration });
    return response.data;
};

export const getBenchmarkStatus = async (jobId: string) => {
    const response = await api.get(`/benchmark/status/${jobId}`);
    return response.data;
};

export const cancelBenchmark = async (jobId: string) => {
    await api.post(`/benchmark/cancel/${jobId}`);
};
