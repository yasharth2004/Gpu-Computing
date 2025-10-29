# 🧪 Testing GPU Scheduler WITHOUT a GPU

## ✅ Good News: You Can Test Everything!

Your GPU Scheduler works in **simulation mode** on systems without NVIDIA GPUs (like Macs). All features work except actual GPU hardware monitoring.

---

## 🚀 Complete Testing Guide

### Step 1: Start the Server (Terminal 1)

```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"
python main.py web --port 5000
```

**Expected warnings (NORMAL):**
```
Failed to initialize NVML: NVML Shared Library Not Found
GPU monitoring not available
```
✅ This is fine! System will simulate GPUs.

---

### Step 2: Open Dashboard

Open your browser: **http://localhost:5000**

You should see:
- Dashboard with statistics (0 jobs initially)
- GPU Utilization chart (flat at 0)
- Job Status Distribution chart
- Navigation menu: Dashboard, Jobs, GPUs, Metrics

---

### Step 3: Test Job Submission (Terminal 2 - NEW WINDOW)

```bash
cd "/Users/yasharthkesarwani/Documents/GPU project"

# Test 1: Submit a simple command
python main.py cli submit "echo 'Test job 1'" --gpus 1 --priority 5

# Test 2: Submit a sleep job (simulates long-running task)
python main.py cli submit "sleep 30" --gpus 1 --priority 8

# Test 3: Submit a Python command
python main.py cli submit "python -c 'import time; print(\"Processing...\"); time.sleep(10)'" --gpus 2 --priority 6
```

**Expected output:**
```
✓ Job submitted successfully!
Job ID: job-abc12345
Status: queued
Track your job: gpu-scheduler status job-abc12345
```

---

### Step 4: Monitor Jobs

#### Via CLI:
```bash
# List all jobs
python main.py cli list-jobs

# Check specific job (use job ID from submit)
python main.py cli status job-abc12345

# Check GPU status (will show simulated GPUs)
python main.py cli gpus
```

#### Via Dashboard:
1. Refresh browser: http://localhost:5000
2. Click **"Jobs"** tab
3. See your submitted jobs
4. Watch status change from "queued" → "running" → "completed"

---

### Step 5: Test Job Control

```bash
# Submit a long job
JOB_ID=$(python main.py cli submit "sleep 60" --gpus 1 --priority 5 | grep "Job ID" | awk '{print $3}')

# Pause it
python main.py cli pause $JOB_ID

# Resume it
python main.py cli resume $JOB_ID

# Cancel it
python main.py cli cancel $JOB_ID
```

---

### Step 6: Test Different Scheduling Policies

Stop the server (Ctrl+C in Terminal 1), then restart with different policies:

```bash
# Test FIFO (First In First Out)
python main.py scheduler --policy fifo

# Test Priority-based
python main.py scheduler --policy priority

# Test Adaptive scheduling
python main.py scheduler --policy adaptive

# Test Fairness policy
python main.py scheduler --policy fairness
```

---

### Step 7: Test REST API Directly

```bash
# Check server health
curl http://localhost:5000/api/health

# Get system stats
curl http://localhost:5000/api/stats | python -m json.tool

# List all jobs
curl http://localhost:5000/api/jobs | python -m json.tool

# Submit job via API
curl -X POST http://localhost:5000/api/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "user": "test-user",
    "command": "echo Hello API",
    "gpu_count": 1,
    "priority": 5
  }' | python -m json.tool

# Get GPU status
curl http://localhost:5000/api/gpus | python -m json.tool
```

---

## 🎯 Comprehensive Test Script

Save this as `test_scheduler.sh` and run it:

```bash
#!/bin/bash

echo "🧪 Testing GPU Scheduler (No GPU Required)"
echo "=========================================="

cd "/Users/yasharthkesarwani/Documents/GPU project"

# Test 1: Health check
echo "✓ Test 1: Health Check"
curl -s http://localhost:5000/api/health
echo -e "\n"

# Test 2: Submit multiple jobs
echo "✓ Test 2: Submitting 5 test jobs..."
for i in {1..5}; do
    python main.py cli submit "echo 'Job $i'; sleep 5" --gpus 1 --priority $i 2>/dev/null | grep "Job ID"
done
echo ""

# Test 3: List jobs
echo "✓ Test 3: Listing all jobs..."
python main.py cli list-jobs 2>/dev/null
echo ""

# Test 4: GPU status
echo "✓ Test 4: Checking GPU status..."
python main.py cli gpus 2>/dev/null
echo ""

# Test 5: System stats
echo "✓ Test 5: System statistics..."
curl -s http://localhost:5000/api/stats | python -m json.tool
echo ""

echo "✅ All tests completed!"
echo "📊 Check dashboard: http://localhost:5000"
```

Make it executable and run:
```bash
chmod +x test_scheduler.sh
./test_scheduler.sh
```

---

## 🔍 What Gets Tested Without GPU

### ✅ WORKS PERFECTLY:
1. **Job Submission** - Submit any command/script
2. **Job Queue Management** - FIFO, Priority, Adaptive, Fairness
3. **Job Status Tracking** - queued, running, completed, failed
4. **Job Control** - Pause, resume, cancel
5. **Web Dashboard** - All UI features
6. **REST API** - All 12 endpoints
7. **CLI Commands** - All 8 commands
8. **Database** - Job persistence, metrics storage
9. **Scheduling Policies** - All 4 policies work
10. **Process Management** - Actual process execution

### ⚠️ SIMULATED (No actual GPU needed):
1. **GPU Monitoring** - Shows 0 GPUs (expected)
2. **GPU Utilization** - Will be 0% (expected)
3. **GPU Memory** - Not tracked (expected)

---

## 🎓 Real-World Test Scenarios

### Scenario 1: Machine Learning Training (Simulated)

```bash
# Create a fake training script
cat > fake_training.py << 'EOF'
import time
import random

print("Starting training...")
for epoch in range(5):
    print(f"Epoch {epoch+1}/5")
    time.sleep(2)
    loss = random.uniform(0.1, 0.5)
    print(f"  Loss: {loss:.4f}")
print("Training complete!")
EOF

# Submit it
python main.py cli submit "python fake_training.py" --gpus 1 --priority 8
```

### Scenario 2: Multiple Users

```bash
# Submit jobs as different users
python main.py cli submit "sleep 20" --gpus 1 --priority 5 --user alice
python main.py cli submit "sleep 20" --gpus 1 --priority 5 --user bob
python main.py cli submit "sleep 20" --gpus 1 --priority 5 --user charlie

# Check fairness policy
python main.py scheduler --policy fairness
```

### Scenario 3: Priority Testing

```bash
# Submit low priority
python main.py cli submit "echo 'Low priority'; sleep 30" --gpus 1 --priority 1

# Submit high priority (should jump queue)
python main.py cli submit "echo 'High priority'; sleep 5" --gpus 1 --priority 10

# Watch in dashboard - high priority runs first!
```

### Scenario 4: Load Testing

```bash
# Submit many jobs at once
for i in {1..20}; do
    python main.py cli submit "echo 'Job $i'; sleep $((RANDOM % 10 + 5))" --gpus 1 --priority $((RANDOM % 10 + 1)) &
done
wait

# Watch the queue process them
python main.py cli list-jobs
```

---

## 📊 Monitoring Your Tests

### Dashboard Monitoring
Open: http://localhost:5000

Watch in real-time:
- **Total Jobs** count increasing
- **Running** jobs (should be ≤ available GPUs)
- **Queued** jobs waiting
- **Job Status Distribution** pie chart
- **GPU Utilization** (will be 0% without real GPU)

### CLI Monitoring
```bash
# Watch jobs update in real-time
watch -n 2 'cd "/Users/yasharthkesarwani/Documents/GPU project" && python main.py cli list-jobs 2>/dev/null'
```

### API Monitoring
```bash
# Continuously check stats
while true; do
    clear
    curl -s http://localhost:5000/api/stats | python -m json.tool
    sleep 2
done
```

---

## 🐛 Testing Error Handling

### Test 1: Invalid Command
```bash
python main.py cli submit "nonexistent_command_xyz" --gpus 1 --priority 5
# Should fail gracefully
```

### Test 2: Cancel Non-existent Job
```bash
python main.py cli cancel job-fake123
# Should show error message
```

### Test 3: Submit Without Server
```bash
# Stop server, then try:
python main.py cli submit "echo test" --gpus 1 --priority 5
# Should show connection error
```

### Test 4: Port Already in Use
```bash
# Start two servers on same port
python main.py web --port 5000 &
python main.py web --port 5000
# Second should fail with clear message
```

---

## ✅ Success Checklist

Test each item:

- [ ] Server starts without errors
- [ ] Dashboard loads at http://localhost:5000
- [ ] Submit job via CLI shows success message
- [ ] `list-jobs` shows submitted jobs
- [ ] Jobs appear in dashboard
- [ ] Job status changes from queued → running → completed
- [ ] Can pause a running job
- [ ] Can resume a paused job
- [ ] Can cancel a job
- [ ] API health check returns "ok"
- [ ] GPU status shows 0 GPUs (expected)
- [ ] Different policies can be selected
- [ ] Multiple jobs queue correctly
- [ ] Jobs complete successfully

---

## 🎉 When All Tests Pass

You have successfully:
✅ Built a complete GPU Job Scheduler
✅ Tested all components without needing a GPU
✅ Verified job submission, queuing, and execution
✅ Confirmed web dashboard works
✅ Validated CLI and API functionality

---

## 🚀 Next Steps: Deploy to GPU Server

When you have access to a GPU server:

1. **Copy project to GPU server**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start server**:
   ```bash
   python main.py web --port 5000
   ```
4. **System automatically detects GPUs!**
   - GPU monitoring activates
   - Real GPU utilization tracked
   - GPU memory monitored
   - Jobs assigned to physical GPUs

**No code changes needed!** The system automatically switches from simulation to real GPU mode.

---

## 💡 Pro Tips

1. **Keep logs**: Server output shows all job activity
2. **Test incrementally**: Start with 1 job, then increase
3. **Use priorities**: Test how high-priority jobs jump the queue
4. **Try different policies**: Each has different behavior
5. **Check database**: Jobs persist in `~/.gpu_scheduler/jobs.db`

---

**🎯 You can test everything without a GPU! The system simulates GPU resources for development.**

**Start testing**: See `test_scheduler.sh` script above!
