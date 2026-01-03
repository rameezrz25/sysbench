import psutil
import platform
import cpuinfo
import time
from app.models.system import (
    SystemSummary, CpuInfo, MemoryInfo, GpuInfo, DiskInfo, NetworkInfo
)
import GPUtil
import socket

class SystemService:
    def __init__(self):
        self._cpu_info_static = cpuinfo.get_cpu_info()

    def get_cpu_info(self) -> CpuInfo:
        freq = psutil.cpu_freq()
        return CpuInfo(
            brand=self._cpu_info_static.get("brand_raw", "Unknown"),
            arch=platform.machine(),
            bits=self._cpu_info_static.get("bits", 64),
            count_physical=psutil.cpu_count(logical=False) or 1,
            count_logical=psutil.cpu_count(logical=True) or 1,
            frequency_current=freq.current if freq else 0,
            frequency_min=freq.min if freq else 0,
            frequency_max=freq.max if freq else 0,
            usage_percent=psutil.cpu_percent(interval=None),
            usage_per_core=psutil.cpu_percent(interval=None, percpu=True)
        )

    def get_memory_info(self) -> MemoryInfo:
        vm = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return MemoryInfo(
            total=vm.total,
            available=vm.available,
            used=vm.used,
            percent=vm.percent,
            swap_total=swap.total,
            swap_used=swap.used,
            swap_percent=swap.percent
        )

    def get_gpu_info(self) -> list[GpuInfo]:
        gpus = []
        try:
            # GPUtil works mainly for NVIDIA
            nvidia_gpus = GPUtil.getGPUs()
            for gpu in nvidia_gpus:
                gpus.append(GpuInfo(
                    id=gpu.id,
                    name=gpu.name,
                    load=gpu.load * 100,
                    memory_total=gpu.memoryTotal,
                    memory_used=gpu.memoryUsed,
                    memory_free=gpu.memoryFree,
                    temperature=gpu.temperature,
                    driver=gpu.driver
                ))
        except Exception:
            pass
        
        # Fallback/Additional check could be added here for macOS/AMD if needed
        # MacOS GPUtil usually fails or returns empty. 
        # For now, return empty list if none found.
        return gpus

    def get_disk_info(self) -> list[DiskInfo]:
        disks = []
        for part in psutil.disk_partitions():
            if "snap" in part.mountpoint: # Filter snaps on linux
                continue
            try:
                usage = psutil.disk_usage(part.mountpoint)
                disks.append(DiskInfo(
                    device=part.device,
                    mountpoint=part.mountpoint,
                    fstype=part.fstype,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent
                ))
            except PermissionError:
                continue
        return disks

    def get_network_info(self) -> list[NetworkInfo]:
        nets = []
        addrs = psutil.net_if_addrs()
        for name, snics in addrs.items():
            for snic in snics:
                if snic.family == socket.AF_INET:
                    nets.append(NetworkInfo(
                        interface=name,
                        address=snic.address,
                        netmask=snic.netmask,
                        broadcast=snic.broadcast
                    ))
        return nets

    def get_system_summary(self) -> SystemSummary:
        return SystemSummary(
            os=f"{platform.system()} {platform.release()}",
            hostname=platform.node(),
            kernel=platform.version(),
            uptime_seconds=time.time() - psutil.boot_time(),
            boot_time_timestamp=psutil.boot_time(),
            cpu=self.get_cpu_info(),
            memory=self.get_memory_info(),
            disks=self.get_disk_info(),
            gpus=self.get_gpu_info(),
            networks=self.get_network_info()
        )
