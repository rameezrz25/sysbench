from fastapi import APIRouter, HTTPException
from app.services.system_service import SystemService
from app.services.benchmark_service import BenchmarkService
from app.models.system import SystemSummary, CpuInfo, MemoryInfo, DiskInfo, GpuInfo
from pydantic import BaseModel

router = APIRouter()
system_service = SystemService()
benchmark_service = BenchmarkService()

@router.get("/system/summary", response_model=SystemSummary)
def get_system_summary():
    return system_service.get_system_summary()

@router.get("/system/cpu", response_model=CpuInfo)
def get_cpu_info():
    return system_service.get_cpu_info()

@router.get("/system/memory", response_model=MemoryInfo)
def get_memory_info():
    return system_service.get_memory_info()

@router.get("/system/gpu", response_model=list[GpuInfo])
def get_gpu_info():
    return system_service.get_gpu_info()

@router.get("/system/storage", response_model=list[DiskInfo])
def get_disk_info():
    return system_service.get_disk_info()

class BenchmarkStartRequest(BaseModel):
    type: str # cpu_single, cpu_multi, memory, disk
    duration: int = 10

class BenchmarkResponse(BaseModel):
    job_id: str

@router.post("/benchmark/run", response_model=BenchmarkResponse)
async def run_benchmark(req: BenchmarkStartRequest):
    valid_types = ["cpu_single", "cpu_multi", "memory", "disk"]
    if req.type not in valid_types:
        raise HTTPException(status_code=400, detail="Invalid benchmark type")
    
    job_id = benchmark_service.start_benchmark(req.type, req.duration)
    return {"job_id": job_id}

@router.get("/benchmark/status/{job_id}")
def get_benchmark_status(job_id: str):
    status = benchmark_service.get_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Benchmark not found")
    return status

@router.post("/benchmark/cancel/{job_id}")
def cancel_benchmark(job_id: str):
    benchmark_service.stop_benchmark(job_id)
    return {"message": "Benchmark cancelled"}
