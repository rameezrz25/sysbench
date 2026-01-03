import React from 'react';
import { clsx } from 'clsx';
import { Cpu, SquareActivity, HardDrive, Wifi } from 'lucide-react';

interface InfoCardProps {
    title: string;
    value: string | number;
    subValue?: string;
    icon: 'cpu' | 'memory' | 'disk' | 'network';
    className?: string;
}

const icons = {
    cpu: Cpu,
    memory: SquareActivity,
    disk: HardDrive,
    network: Wifi,
};

export const InfoCard: React.FC<InfoCardProps> = ({ title, value, subValue, icon, className }) => {
    const Icon = icons[icon];

    return (
        <div className={clsx("bg-gray-800 p-6 rounded-xl shadow-lg border border-gray-700", className)}>
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-gray-400 font-medium text-sm uppercase tracking-wider">{title}</h3>
                <div className="p-2 bg-gray-700/50 rounded-lg text-blue-400">
                    <Icon size={20} />
                </div>
            </div>
            <div className="flex flex-col gap-1">
                <span className="text-2xl font-bold text-white">{value}</span>
                {subValue && <span className="text-sm text-gray-500">{subValue}</span>}
            </div>
        </div>
    );
};
