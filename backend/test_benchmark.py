import sys
import os
import asyncio
import time

# Ensure we can import app
sys.path.append(os.getcwd())

from app.services.benchmark_service import BenchmarkService

async def main():
    print("Initializing service...")
    service = BenchmarkService()
    print("Starting cpu_single...")
    try:
        job_id = service.start_benchmark("cpu_single", 5)
        print(f"Started job: {job_id}")
        
        for _ in range(6):
            await asyncio.sleep(1)
            status = service.get_status(job_id)
            print(f"Status: {status.status}, Progress: {status.progress}")
            if status.status == "completed":
                break
        
        print("Done.")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
