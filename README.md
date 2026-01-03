# SysBench - Cross-Platform System Benchmarking

SysBench is a modern, cross-platform web application for benchmarking system performance (CPU, Memory, Disk, GPU). It features a Python FastAPI backend and a React + Tailwind CSS frontend.

![SysBench Demo](demo.png)

## Features
- **Real-time Monitoring**: Live CPU, RAM, and Disk usage charts.
- **Hardware Info**: Detailed specs for your CPU, GPU, Motherboard, and Storage.
- **Benchmarks**:
    - **CPU**: Single-core and Multi-core stress tests.
    - **Memory**: Throughput testing.
    - **Disk**: IOPS and Speed testing (non-destructive).
- **Cross-Platform**: Runs on Linux, macOS, and Windows.

## Tech Stack
- **Backend**: Python 3.9+, FastAPI, Uvicorn, Multiprocessing.
- **Frontend**: React 18, TypeScript, Tailwind CSS, Recharts.
- **Transport**: JSON over HTTP (REST).

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Node.js 16 or higher

### 1. Backend Setup (Terminal 1)
 Navigate to the backend directory, install dependencies, and start the server.

```bash
cd sysbench/backend

# Install dependencies
pip install -r requirements.txt

# Run the server
python -m app.main
```
*The Backend API will start at http://localhost:8000*
*Interactive API Docs available at http://localhost:8000/docs*

### 2. Frontend Setup (Terminal 2)
In a new terminal window, navigate to the frontend directory.

```bash
cd sysbench/frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```
*The Frontend Dashboard will launch at http://localhost:5173*

## 🛠 Benchmarking Logic
Benchmarks are designed to be safe and are run in separate processes to avoid freezing the main application.
- **CPU tests**: Run heavy mathematical operations (matrix/prime calcs) in isolated processes.
- **Disk tests**: Write temporary files to the system temp directory and clean them up automatically.
- **Memory tests**: Allocate buffers in RAM to test throughput.

## License
MIT
