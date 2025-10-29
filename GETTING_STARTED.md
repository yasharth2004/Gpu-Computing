# 🚀 QUICK START GUIDE

## GPU Job Scheduler - Get Started in 5 Minutes

### Step 1: Install Dependencies (1 minute)

```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"

# Install Python dependencies
pip install -r requirements.txt
```

### Step 2: Start the System (1 minute)

**Option A: Web Dashboard (Recommended)**
```bash
# Start web server + scheduler
python main.py web --port 5000

# Open browser to: http://localhost:5000
```

**Option B: CLI Only**
```bash
# Start scheduler in background
python main.py scheduler --policy fifo &

# Use CLI commands
python main.py cli list
```

### Step 3: Submit Your First Job (1 minute)

```bash
# Submit example PyTorch training job
python main.py cli submit "python experiments/pytorch_training.py --epochs 5" \
    --gpus 1 \
    --priority 5

# You'll get a job ID, then monitor it:
python main.py cli status <job-id>
```

### Step 4: Monitor Status (1 minute)

```bash
# View all jobs
python main.py cli list

# Check GPU status
python main.py cli gpus

# Or use web dashboard at http://localhost:5000
```

### Step 5: Control Jobs (1 minute)

```bash
# Pause a job
python main.py cli pause <job-id>

# Resume it
python main.py cli resume <job-id>

# Cancel it
python main.py cli cancel <job-id>
```

---

## 📁 What Was Created

### Complete GPU Job Scheduler (3,500+ lines)

**Core Components:**
- ✅ 4 scheduling policies (FIFO, Priority, Adaptive, Fairness)
- ✅ GPU monitoring with PyNVML
- ✅ Job execution with pause/resume
- ✅ Checkpoint support for PyTorch/TensorFlow
- ✅ SQLite database for persistence
- ✅ Flask web dashboard
- ✅ CLI interface with 10+ commands

**Files Created:** 35+ Python files
- `scheduler/` - Core scheduling engine
- `monitoring/` - GPU and job monitoring
- `execution/` - Job execution system
- `storage/` - Database and persistence
- `web_dashboard/` - Web interface
- `cli/` - Command-line tools
- `experiments/` - Example ML jobs

---

## 🎯 Common Use Cases

### 1. Run ML Training Job
```bash
python main.py cli submit "python my_training.py" --gpus 2 --priority 8
```

### 2. Monitor All Jobs
```bash
python main.py cli list
```

### 3. Check GPU Utilization
```bash
python main.py cli gpus
```

### 4. Use REST API
```bash
# Submit via API
curl -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{"user": "me", "command": "python train.py", "gpu_count": 1}'

# Get status
curl http://localhost:5000/api/jobs
```

---

## 🔍 Project Structure

```
GPU project/
├── main.py                   # Entry point - START HERE
├── requirements.txt          # Dependencies
├── GPU_SCHEDULER_README.md   # Full documentation
├── PROJECT_COMPLETE.md       # Project summary
│
├── scheduler/               # Scheduling engine (900 lines)
├── monitoring/              # GPU monitoring (700 lines)
├── execution/               # Job execution (500 lines)
├── storage/                 # Database (400 lines)
├── web_dashboard/           # Web UI (600 lines)
├── cli/                     # CLI tools (400 lines)
├── experiments/             # Example jobs
│
└── old_visualization_project/  # Original React project (backed up)
```

---

## 📚 Documentation

1. **GPU_SCHEDULER_README.md** - Complete user guide
2. **PROJECT_COMPLETE.md** - Implementation summary
3. **docs/API.md** - REST API documentation
4. **IMPLEMENTATION_GUIDE.md** - Development roadmap

---

## 🎓 Learn More

### Scheduling Policies

**FIFO** - First-In-First-Out
```bash
python main.py scheduler --policy fifo
```

**Priority** - Priority-based with preemption
```bash
python main.py scheduler --policy priority
```

**Adaptive** - Smart scheduling with wait time consideration
```bash
python main.py scheduler --policy adaptive
```

**Fairness** - Fair GPU time across users
```bash
python main.py scheduler --policy fairness
```

---

## ⚠️ Important Notes

### GPU Requirements
- Requires NVIDIA GPU with CUDA
- PyNVML for monitoring
- Without GPU: System works but monitoring limited

### Configuration
- Edit `config.json` to customize
- Set environment variables: `GPU_SCHEDULER_*`
- Default port: 5000

### Data Storage
- Jobs stored in `scheduler.db` (SQLite)
- Checkpoints in `checkpoints/`
- Logs in `logs/`

---

## 🐛 Troubleshooting

### "Cannot connect to scheduler server"
```bash
# Make sure web server is running
python main.py web --port 5000
```

### "GPU access failed"
```bash
# Check NVIDIA drivers
nvidia-smi

# Install PyNVML
pip install pynvml
```

### "Module not found"
```bash
# Install dependencies
pip install -r requirements.txt
```

---

## 🚀 Next Steps

1. **Read Full Documentation**: `GPU_SCHEDULER_README.md`
2. **Try Example Jobs**: `experiments/pytorch_training.py`
3. **Explore Web Dashboard**: http://localhost:5000
4. **Check API Docs**: `docs/API.md`
5. **Review Implementation**: `PROJECT_COMPLETE.md`

---

## 💡 Tips

- Use web dashboard for visual monitoring
- Use CLI for automation/scripts
- Use API for integration with other tools
- Check logs in `logs/` directory
- Monitor GPU usage with `nvidia-smi`

---

## ✅ System Status

| Component | Status | Description |
|-----------|--------|-------------|
| Core Scheduler | ✅ Ready | 4 policies implemented |
| GPU Monitoring | ✅ Ready | PyNVML integration |
| Job Execution | ✅ Ready | Pause/resume support |
| Web Dashboard | ✅ Ready | Flask + Chart.js |
| CLI Interface | ✅ Ready | 10+ commands |
| Database | ✅ Ready | SQLite persistence |
| Documentation | ✅ Ready | 600+ lines |

---

**Ready to use! Start with: `python main.py web`**

For questions, see `GPU_SCHEDULER_README.md` or `PROJECT_COMPLETE.md`
