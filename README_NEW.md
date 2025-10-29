# 🚀 GPU Job Scheduler

A comprehensive GPU job scheduling system with intelligent resource management, real-time monitoring, and a modern web dashboard. Built with Python, Flask, and PyTorch.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![PyTorch](https://img.shields.io/badge/PyTorch-2.5.1-orange)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![CUDA](https://img.shields.io/badge/CUDA-12.1-brightgreen)

## ✨ Features

### 🎯 Core Functionality
- **Multiple Scheduling Policies**: FIFO, Priority-based, Adaptive, and Fair-share scheduling
- **GPU Resource Management**: Intelligent allocation and monitoring of NVIDIA GPUs
- **Job Queue Management**: Priority queuing with preemption support
- **Real-time Monitoring**: Live GPU utilization, memory, and temperature tracking
- **Checkpoint Support**: Save and resume job states
- **Web Dashboard**: Modern, responsive UI for job management and visualization

### 📊 Dashboard Features
- **Real-time Job Tracking**: Monitor queued, running, and completed jobs
- **GPU Metrics**: Live utilization charts and system health monitoring
- **Performance Analytics**: Job completion rates, waiting times, and throughput
- **Interactive Controls**: Create, pause, resume, and cancel jobs
- **Demo Mode**: Generate realistic ML workload simulations

### 🔧 Advanced Features
- **Cross-platform GPU Detection**: Automatic NVIDIA GPU detection (Windows/Linux)
- **Process Isolation**: Windows-compatible subprocess management with proper signal handling
- **Flexible Configuration**: YAML-based configuration system
- **RESTful API**: Complete API for programmatic job submission and monitoring
- **CLI Interface**: Command-line tools for job management

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- NVIDIA GPU with CUDA support (optional, CPU fallback available)
- NVIDIA drivers and CUDA toolkit installed

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Ranaprince19/K8_Backend.git
cd "GPU project"
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Install PyTorch with CUDA support** (optional but recommended)
```bash
# For CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Verify installation
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

4. **Start the web server**
```bash
python main.py web --port 5000
```

5. **Open your browser**
```
http://localhost:5000
```

## 📖 Usage

### Web Dashboard

**Dashboard** (`http://localhost:5000/`)
- View system overview with real-time statistics
- Generate demo jobs for testing
- Monitor GPU utilization charts

**Jobs Page** (`http://localhost:5000/jobs`)
- Create new jobs with custom commands
- Filter and search existing jobs
- Control job execution (pause/resume/cancel)
- View detailed job information

**GPUs Page** (`http://localhost:5000/gpus`)
- Monitor all available GPUs
- View utilization, memory, and temperature
- Simulate GPU workloads for testing

**Metrics Page** (`http://localhost:5000/metrics`)
- View performance analytics
- Compare scheduling policies
- Get AI-powered policy recommendations

### CLI Usage

**Submit a job**
```bash
python main.py cli submit "python train.py" --gpus 1 --priority 5
```

**List all jobs**
```bash
python main.py cli list
```

**Get job status**
```bash
python main.py cli status JOB_ID
```

**Cancel a job**
```bash
python main.py cli cancel JOB_ID
```

### Python API

```python
from scheduler.core import GPUScheduler
from storage.database import Database

# Initialize scheduler
scheduler = GPUScheduler(policy_name='priority')
db = Database()

# Create a job
job_data = {
    'user': 'alice',
    'command': 'python experiments/quick_demo.py',
    'gpu_count': 1,
    'priority': 5,
    'estimated_duration': 300
}
job = db.create_job(**job_data)

# Start scheduler
scheduler.start()
```

## 🏗️ Project Structure

```
GPU project/
├── scheduler/          # Core scheduling logic
│   ├── core.py        # Main scheduler implementation
│   ├── policies.py    # Scheduling policies (FIFO, Priority, etc.)
│   └── queue.py       # Job queue management
├── execution/         # Job execution management
│   ├── job_manager.py     # Job lifecycle management
│   ├── process_manager.py # Process creation and monitoring
│   └── checkpoint_handler.py # Checkpoint management
├── monitoring/        # GPU monitoring
│   └── gpu_monitor.py # NVIDIA GPU metrics collection
├── storage/          # Data persistence
│   ├── database.py   # SQLite database interface
│   └── models.py     # Data models
├── web_dashboard/    # Web interface
│   ├── app.py        # Flask application
│   ├── templates/    # HTML templates
│   └── static/       # CSS, JS, assets
├── cli/              # Command-line interface
├── experiments/      # Demo and test workloads
│   └── quick_demo.py # GPU/CPU test workload
├── demo/             # Demo data generators
│   └── demo_data.py  # Realistic ML workload templates
├── configs/          # Configuration files
├── docs/             # Documentation
└── main.py           # Entry point
```

## 🔧 Configuration

Edit `configs/scheduler.yaml` to customize:
- Default scheduling policy
- GPU allocation strategy
- Job queue limits
- Checkpoint settings
- Monitoring intervals

## 🧪 Running Tests

```bash
# Test GPU detection
python -c "import torch; print('CUDA:', torch.cuda.is_available())"

# Test job execution
python experiments/quick_demo.py

# Check database status
python check_db_status.py

# Clean database
python delete_all_jobs.py
```

## 🐛 Troubleshooting

**GPU not detected**
```bash
# Check NVIDIA drivers
nvidia-smi

# Verify CUDA installation
python -c "import torch; print(torch.version.cuda)"
```

**Jobs stuck in "running" state**
- Check log files in `logs/` directory
- Verify child process permissions
- Ensure sufficient disk space

**Port already in use**
```bash
# Use a different port
python main.py web --port 5001
```

## 📊 Supported Scheduling Policies

1. **FIFO (First-In-First-Out)**: Jobs executed in arrival order
2. **Priority**: Higher priority jobs scheduled first
3. **Adaptive**: Dynamic adjustment based on system load
4. **Fair-share**: Equal resource distribution among users

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 👥 Authors

- **Ranaprince19** - Initial development

## 🙏 Acknowledgments

- PyTorch for GPU computation support
- NVIDIA for CUDA and GPU monitoring tools
- Flask for the web framework
- Chart.js for visualization

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**⭐ Star this repo if you find it useful!**
