from pydantic import BaseModel
from typing import List, Optional

class CpuInfo(BaseModel):
    brand: str
    arch: str
    bits: int
    count_physical: int
    count_logical: int
    frequency_current: float
    frequency_min: float
    frequency_max: float
    usage_percent: float
    usage_per_core: List[float]

class MemoryInfo(BaseModel):
    total: int
    available: int
    used: int
    percent: float
    swap_total: int
    swap_used: int
    swap_percent: float

class GpuInfo(BaseModel):
    id: int
    name: str
    load: float
    memory_total: float
    memory_used: float
    memory_free: float
    temperature: float
    driver: str

class DiskInfo(BaseModel):
    device: str
    mountpoint: str
    fstype: str
    total: int
    used: int
    free: int
    percent: float

class NetworkInfo(BaseModel):
    interface: str
    address: str
    netmask: Optional[str] = None
    broadcast: Optional[str] = None

class SystemSummary(BaseModel):
    os: str
    hostname: str
    kernel: str
    uptime_seconds: float
    boot_time_timestamp: float
    cpu: CpuInfo
    memory: MemoryInfo
    disks: List[DiskInfo]
    gpus: List[GpuInfo]
    networks: List[NetworkInfo]
