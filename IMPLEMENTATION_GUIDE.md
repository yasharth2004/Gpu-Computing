# GPU Job Scheduler - Implementation Guide

## ⚠️ IMPORTANT: Project Scope Change

This is a **complete system overhaul**. The original visualization project has been backed up to `old_visualization_project/`.

The new GPU Job Scheduler is a **production-grade, enterprise-level system** that requires:
- 6-8 weeks of development time
- 3,500+ lines of Python code
- Multiple complex subsystems
- Extensive testing and benchmarking

## 🎯 What We're Building

A lightweight, user-space GPU job scheduler for ML workloads that:
1. Manages GPU resource allocation across multiple ML training jobs
2. Implements 4 intelligent scheduling policies
3. Provides real-time monitoring via web dashboard
4. Handles job checkpointing and graceful preemption
5. Operates without root/admin privileges

## 📋 Implementation Roadmap

### Phase 1: Core Infrastructure (Week 1-2)
**Files to Create:**
```
scheduler/
├── __init__.py ✅ Created
├── core.py ✅ Created  
├── queue.py
├── config.py
└── policies/
    ├── __init__.py
    ├── base.py
    ├── fifo.py
    ├── priority.py
    └── adaptive.py
```

**Key Tasks:**
- [ ] Implement JobQueue with priority heap
- [ ] Create base SchedulingPolicy abstract class
- [ ] Implement FIFO, Priority, Adaptive policies
- [ ] Configuration management system

### Phase 2: GPU Monitoring (Week 2-3)
**Files to Create:**
```
monitoring/
├── __init__.py
├── gpu_monitor.py
├── job_monitor.py
└── metrics_collector.py
```

**Key Tasks:**
- [ ] PyNVML integration for GPU stats
- [ ] Process monitoring with psutil
- [ ] Metrics collection and storage
- [ ] Real-time GPU utilization tracking

### Phase 3: Job Execution (Week 3-4)
**Files to Create:**
```
execution/
├── __init__.py
├── job_manager.py
├── process_manager.py
└── checkpoint_handler.py
```

**Key Tasks:**
- [ ] Subprocess management with CUDA_VISIBLE_DEVICES
- [ ] SIGSTOP/SIGCONT for pause/resume
- [ ] PyTorch/TensorFlow checkpoint integration
- [ ] Graceful job termination

### Phase 4: Web Dashboard (Week 4-5)
**Files to Create:**
```
web_dashboard/
├── app.py
├── api.py
├── static/
│   ├── css/dashboard.css
│   └── js/dashboard.js
└── templates/
    ├── index.html
    ├── jobs.html
    └── metrics.html
```

**Key Tasks:**
- [ ] Flask application with REST API
- [ ] Real-time updates (WebSocket/SSE)
- [ ] Interactive charts (Chart.js/Plotly)
- [ ] Job management UI

### Phase 5: CLI Interface (Week 5-6)
**Files to Create:**
```
cli/
├── __init__.py
├── main.py
└── commands/
    ├── submit.py
    ├── status.py
    ├── control.py
    └── config.py
```

**Key Tasks:**
- [ ] Click-based CLI framework
- [ ] Job submission and management commands
- [ ] Status and monitoring commands
- [ ] Configuration management

### Phase 6: Database & Storage (Week 6)
**Files to Create:**
```
storage/
├── __init__.py
├── database.py
├── models.py
└── migrations/
```

**Key Tasks:**
- [ ] SQLite database setup
- [ ] SQLAlchemy models (Job, Metric, User)
- [ ] Alembic migrations
- [ ] Data persistence layer

### Phase 7: Testing & Documentation (Week 7-8)
**Files to Create:**
```
tests/
├── test_scheduler.py
├── test_policies.py
├── test_monitoring.py
└── integration_tests/

docs/
├── API.md
├── DEPLOYMENT.md
└── POLICIES.md
```

**Key Tasks:**
- [ ] Unit tests (90%+ coverage)
- [ ] Integration tests
- [ ] Benchmarking suite
- [ ] Complete documentation

## 🛠️ Quick Start (What to Do Now)

Given the complexity, here are your options:

### Option A: Full Implementation (6-8 weeks)
1. **Review Requirements:**
   - Study the PDF specification thoroughly
   - Understand each component's role
   - Plan architecture decisions

2. **Set Up Development Environment:**
   ```bash
   cd "/Users/yasharthkesarwani/Documents/GPU project"
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Start with Core Scheduler:**
   - Implement Phase 1 (Core Infrastructure)
   - Test with simple FIFO policy
   - Add GPU monitoring gradually

### Option B: Simplified Version (2-3 weeks)
Create a minimal viable product:
- FIFO scheduling only
- Basic GPU monitoring
- Simple CLI interface
- No web dashboard (CLI only)
- No checkpoint/resume

### Option C: Use Existing Tools
Consider using established solutions:
- **SLURM**: Industry-standard HPC scheduler
- **Kubernetes + GPU Operator**: Cloud-native approach
- **Ray**: Distributed computing framework

## 📦 Dependencies Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Test GPU access
python -c "import pynvml; pynvml.nvmlInit(); print('GPU access OK')"
```

## 🎓 Key Concepts to Understand

### 1. GPU Scheduling
- **Resource Allocation**: Assigning GPUs to jobs
- **Queuing Theory**: Managing job wait times
- **Preemption**: Pausing jobs to free resources

### 2. Process Management
- **SIGSTOP/SIGCONT**: Pausing/resuming processes
- **CUDA_VISIBLE_DEVICES**: GPU visibility control
- **Process Groups**: Managing job processes

### 3. ML Framework Integration
- **PyTorch Checkpointing**: `torch.save(model.state_dict())`
- **TensorFlow Checkpointing**: `model.save_weights()`
- **State Preservation**: Saving/loading training state

### 4. Monitoring
- **PyNVML**: NVIDIA Management Library
- **psutil**: Process and system utilities
- **Metrics Collection**: Time-series data storage

## 🚨 Critical Implementation Notes

### GPU Access
```python
import pynvml

# Initialize NVML
pynvml.nvmlInit()

# Get GPU count
device_count = pynvml.nvmlDeviceGetCount()

# Get GPU handle
handle = pynvml.nvmlDeviceGetHandleByIndex(0)

# Get utilization
utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
print(f"GPU: {utilization.gpu}%, Memory: {utilization.memory}%")
```

### Process Control
```python
import subprocess
import signal
import os

# Launch job
env = os.environ.copy()
env['CUDA_VISIBLE_DEVICES'] = '0,1'  # Use GPUs 0 and 1
process = subprocess.Popen(
    ['python', 'train.py'],
    env=env,
    preexec_fn=os.setsid  # Create process group
)

# Pause job
os.killpg(process.pid, signal.SIGSTOP)

# Resume job
os.killpg(process.pid, signal.SIGCONT)

# Kill job
os.killpg(process.pid, signal.SIGTERM)
```

### Checkpointing
```python
# PyTorch
import torch

# Save checkpoint
torch.save({
    'epoch': epoch,
    'model_state_dict': model.state_dict(),
    'optimizer_state_dict': optimizer.state_dict(),
    'loss': loss
}, 'checkpoint.pt')

# Load checkpoint
checkpoint = torch.load('checkpoint.pt')
model.load_state_dict(checkpoint['model_state_dict'])
optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
```

## 📚 Recommended Resources

### Books
- "Operating Systems: Three Easy Pieces" (Remzi Arpaci-Dusseau)
- "Python Parallel Programming Cookbook" (Giancarlo Zaccone)

### Papers
- "Salus: Fine-Grained GPU Sharing for ML Applications" (Facebook)
- "Gandiva: Introspective Cluster Scheduling for Deep Learning" (Microsoft)

### Documentation
- PyNVML: https://pypi.org/project/pynvml/
- CUDA Programming Guide: https://docs.nvidia.com/cuda/
- Flask Documentation: https://flask.palletsprojects.com/

## 💡 Next Steps

1. **Decide on Scope:**
   - Full implementation (6-8 weeks)
   - Simplified version (2-3 weeks)
   - Use existing tools

2. **If Proceeding with Implementation:**
   - Start with Phase 1 (Core Infrastructure)
   - Create working GPU monitor first
   - Build incrementally with tests

3. **If Using Simplified Approach:**
   - Focus on FIFO scheduling only
   - CLI interface only (no web dashboard)
   - Basic GPU monitoring

4. **Testing:**
   - Create simple test ML jobs
   - Test with multiple concurrent jobs
   - Benchmark improvements

## 🤝 Getting Help

This is a **graduate-level systems programming project**. Don't hesitate to:
- Break it into smaller pieces
- Test each component independently
- Use existing libraries where possible
- Ask for help on specific components

## 📞 Questions?

Consider:
- What is your timeline?
- What is your Python/systems programming experience?
- Do you need all features or can some be simplified?
- Is this for a course project or production use?

---

**Ready to Start?** Begin with Phase 1 and implement the core scheduler with FIFO policy first!
