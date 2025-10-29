# 🎯 Quick Test - No GPU Needed!

## You can test EVERYTHING without a GPU! 🎉

Your Mac doesn't have an NVIDIA GPU, but the scheduler works perfectly in **simulation mode**.

---

## ⚡ Super Quick Test (2 minutes)

### Step 1: Start Server (Terminal 1)
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
python main.py web --port 5000
```

Leave this running! ✋

---

### Step 2: Run Tests (Terminal 2 - New Window)
```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"

# Run the automated test suite
./test_scheduler.sh
```

**That's it!** The script will:
- ✅ Check server health
- ✅ Submit 3 test jobs
- ✅ List all jobs
- ✅ Test job control (pause/resume/cancel)
- ✅ Test API endpoints
- ✅ Show system stats

---

## 🎮 Manual Testing

If you prefer to test manually:

```bash
# 1. Submit a simple job
python main.py cli submit "echo 'Hello GPU Scheduler'" --gpus 1 --priority 5

# 2. List jobs
python main.py cli list-jobs

# 3. Check GPU status (will show 0 GPUs - that's OK!)
python main.py cli gpus

# 4. View in dashboard
open http://localhost:5000
```

---

## 🧪 What You Can Test (No GPU Required)

### ✅ Everything Works:
1. **Job Submission** - Any command/script
2. **Job Queue** - Multiple jobs, priorities
3. **Job Execution** - Actually runs your commands
4. **Job Control** - Pause, resume, cancel
5. **Web Dashboard** - Beautiful UI with charts
6. **REST API** - All 12 endpoints
7. **CLI** - All 8 commands
8. **Database** - Persists jobs
9. **4 Scheduling Policies** - FIFO, Priority, Adaptive, Fairness
10. **Process Management** - Real process control

### ⚠️ What's Simulated:
- GPU count shows 0 (expected - no NVIDIA GPU on Mac)
- GPU utilization is 0% (expected)
- GPU memory not tracked (expected)

**Everything else works perfectly!** 🎉

---

## 📊 See It Working

### Dashboard (Browser):
http://localhost:5000

You'll see:
- Real-time job statistics
- Job status distribution
- Queue visualization
- All submitted jobs

### CLI (Terminal):
```bash
# Watch jobs in real-time
watch -n 2 'python main.py cli list-jobs 2>/dev/null'
```

---

## 🎬 Example Test Session

```bash
# Terminal 1: Start server
python main.py web --port 5000

# Terminal 2: Test it out
cd "/Users/yasharthkesarwani/Documents/GPU project"

# Submit some jobs
python main.py cli submit "sleep 5" --gpus 1 --priority 8
python main.py cli submit "sleep 5" --gpus 1 --priority 5
python main.py cli submit "sleep 5" --gpus 1 --priority 2

# See them
python main.py cli list-jobs

# Open dashboard
open http://localhost:5000
# Watch jobs move from queued → running → completed!
```

---

## 🚀 Advanced Tests

### Test Different Policies:
```bash
# Stop current server (Ctrl+C), then:

# Test FIFO
python main.py scheduler --policy fifo

# Test Priority
python main.py scheduler --policy priority

# Test Adaptive
python main.py scheduler --policy adaptive

# Test Fairness
python main.py scheduler --policy fairness
```

### Load Test:
```bash
# Submit 10 jobs at once
for i in {1..10}; do
    python main.py cli submit "echo 'Job $i'; sleep 3" --gpus 1 --priority $i &
done
```

---

## ✅ Proof It Works

After running tests, check:

1. **Dashboard** shows jobs: http://localhost:5000
2. **Database** has data:
   ```bash
   sqlite3 ~/.gpu_scheduler/jobs.db "SELECT * FROM jobs;"
   ```
3. **Logs** show activity (in Terminal 1)
4. **Jobs actually execute** - you'll see output in logs

---

## 🎓 What This Proves

Your GPU Scheduler:
- ✅ Accepts job submissions
- ✅ Manages job queue
- ✅ Executes jobs (real processes)
- ✅ Tracks job status
- ✅ Provides web interface
- ✅ Has working REST API
- ✅ Has functional CLI
- ✅ Persists data
- ✅ Controls job lifecycle

**All without needing a GPU!**

When deployed on a GPU server:
- System automatically detects GPUs
- GPU monitoring activates
- Jobs get assigned to real GPUs
- **No code changes needed!**

---

## 💡 Key Point

> **The GPU scheduler doesn't NEED GPUs to work.**
> 
> It manages job queues, execution, and scheduling.
> GPU monitoring is just ONE feature that activates when GPUs are present.

Think of it like a restaurant booking system - it works whether the restaurant is open or closed!

---

## 📚 More Info

- **Full Testing Guide**: `TESTING.md`
- **How-To Guide**: `HOWTO.md`
- **Quick Commands**: `COMMANDS.md`
- **User Manual**: `GPU_SCHEDULER_README.md`

---

## 🎉 Ready to Test!

**Terminal 1:**
```bash
python main.py web --port 5000
```

**Terminal 2:**
```bash
./test_scheduler.sh
```

**Browser:**
```
http://localhost:5000
```

**That's it!** 🚀
