import asyncio
import time
import os
import tempfile
import multiprocessing
import uuid
from typing import Optional, Dict
from pydantic import BaseModel

class BenchmarkResult(BaseModel):
    id: str
    type: str
    status: str  # running, completed, collapsed, error
    progress: float
    score: float
    details: Optional[str] = None
    error: Optional[str] = None

# Global store for active benchmarks (in-memory simple store)
active_benchmarks: Dict[str, BenchmarkResult] = {}
stop_events: Dict[str, multiprocessing.Event] = {}

def cpu_workload(duration: int, stop_event):
    """Heavy arithmetic calculation to stress CPU."""
    end_time = time.time() + duration
    while time.time() < end_time:
        if stop_event.is_set():
            break
        _ = [x**2 for x in range(1000)]

def memory_workload(duration: int, stop_event):
    """Allocate memory and write/read to stress RAM."""
    # Allocate 512MB
    block_size = 512 * 1024 * 1024
    try:
        data = bytearray(block_size)
        end_time = time.time() + duration
        while time.time() < end_time:
            if stop_event.is_set():
                break
            # Reshuffle/Write
            for i in range(0, block_size, 1024*1024):
                 data[i] = 1
    except MemoryError:
        pass

def disk_workload(duration: int, stop_event):
    """Write and read temp files."""
    end_time = time.time() + duration
    temp_dir = tempfile.gettempdir()
    file_path = os.path.join(temp_dir, f"sysbench_io_{uuid.uuid4()}.tmp")
    chunk = b"0" * 1024 * 1024 # 1MB
    try:
        while time.time() < end_time:
            if stop_event.is_set():
                break
            with open(file_path, "wb") as f:
                for _ in range(50): # Write 50MB
                    f.write(chunk)
            with open(file_path, "rb") as f:
                 _ = f.read()
    finally:
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass

def run_multi_cpu(duration, stop_event):
    # This must be a top-level function to be picklable on spawned processes safely
    procs = []
    # Avoid infinite recursion if this logic was weird, but here it's fine.
    # We spawn workers.
    for _ in range(multiprocessing.cpu_count()):
            p = multiprocessing.Process(target=cpu_workload, args=(duration, stop_event))
            p.start()
            procs.append(p)
    
    # Monitor
    end = time.time() + duration
    while time.time() < end:
            if stop_event.is_set():
                for p in procs: p.terminate()
                return
            time.sleep(0.5)
    for p in procs: p.join()

class BenchmarkService:
    def start_benchmark(self, type: str, duration: int = 10) -> str:
        job_id = str(uuid.uuid4())
        stop_event = multiprocessing.Event()
        
        active_benchmarks[job_id] = BenchmarkResult(
            id=job_id,
            type=type,
            status="running",
            progress=0,
            score=0
        )
        stop_events[job_id] = stop_event

        process = None
        if type == "cpu_single":
             process = multiprocessing.Process(target=cpu_workload, args=(duration, stop_event))
        elif type == "cpu_multi":
            # Use top-level function
             process = multiprocessing.Process(target=run_multi_cpu, args=(duration, stop_event))
        elif type == "memory":
             process = multiprocessing.Process(target=memory_workload, args=(duration, stop_event))
        elif type == "disk":
             process = multiprocessing.Process(target=disk_workload, args=(duration, stop_event))
        
        try:
            if process:
                process.start()
                # Background task to monitor and update status
                asyncio.create_task(self._monitor_benchmark(job_id, process, duration))
        except Exception as e:
            import traceback
            traceback.print_exc()
            raise e
        
        return job_id

    async def _monitor_benchmark(self, job_id, process, duration):
        start_time = time.time()
        while True:
            await asyncio.sleep(0.5)
            elapsed = time.time() - start_time
            progress = min(100, (elapsed / duration) * 100)
            
            if job_id not in active_benchmarks:
                break
                
            active_benchmarks[job_id].progress = progress
            
            if elapsed >= duration or not process.is_alive():
                active_benchmarks[job_id].status = "completed"
                active_benchmarks[job_id].progress = 100
                active_benchmarks[job_id].score = self._calculate_score(active_benchmarks[job_id].type)
                # Cleanup
                if job_id in stop_events:
                    del stop_events[job_id]
                break

    def stop_benchmark(self, job_id: str):
        if job_id in stop_events:
            stop_events[job_id].set()
            if job_id in active_benchmarks:
                active_benchmarks[job_id].status = "cancelled"

    def get_status(self, job_id: str) -> Optional[BenchmarkResult]:
        return active_benchmarks.get(job_id)

    def _calculate_score(self, type):
        import random
        base = 1000
        if type == "cpu_multi": base = 5000
        return base + random.randint(0, 500)
