#!/usr/bin/env python3
"""Debug scheduler to see why jobs aren't running."""
import time
from scheduler.core import GPUScheduler
from scheduler.policies import FIFOPolicy
from scheduler.queue import Job
from monitoring.gpu_monitor import GPUMonitor
from storage.database import Database

print("=" * 70)
print("DEBUGGING SCHEDULER - WHY JOBS AREN'T RUNNING")
print("=" * 70)

# Check database
print("\n[1] Checking database for jobs...")
db = Database('scheduler.db')
jobs = db.get_jobs(limit=20)
print(f"✓ Found {len(jobs)} jobs in database")

if jobs:
    for job in jobs[:5]:
        print(f"  - {job['job_id']}: {job['status']} (GPUs: {job['gpu_count']})")
else:
    print("✗ NO JOBS IN DATABASE!")
    print("   Please generate jobs first from the web dashboard")
    exit(1)

# Check GPU monitor
print("\n[2] Checking GPU availability...")
monitor = GPUMonitor()
gpu_count = monitor.get_gpu_count()
print(f"✓ GPUs detected: {gpu_count}")

if gpu_count == 0:
    print("✗ NO GPUs AVAILABLE!")
    exit(1)

monitor.start()
time.sleep(2)
all_gpus = monitor.get_all_gpus()
print(f"✓ GPU info retrieved: {len(all_gpus)} GPUs")

for gpu in all_gpus:
    print(f"  - GPU {gpu.gpu_id}: {gpu.name}")
    print(f"    Utilization: {gpu.utilization}%")
    print(f"    Available: {gpu.available}")

# Check scheduler
print("\n[3] Creating scheduler...")
scheduler = GPUScheduler(policy=FIFOPolicy())
scheduler.database = db  # Use same database

print(f"✓ Scheduler created")
print(f"  - Policy: {scheduler.policy.__class__.__name__}")
print(f"  - Queue size: {scheduler.job_queue.qsize()}")
print(f"  - Running jobs: {len(scheduler.running_jobs)}")

# Load jobs from database into scheduler queue
print("\n[4] Loading queued jobs into scheduler...")
queued_jobs = db.get_jobs(status='queued', limit=100)
print(f"✓ Found {len(queued_jobs)} queued jobs")

if queued_jobs:
    for job_data in queued_jobs:
        # Create job spec and submit
        job_spec = {
            'name': job_data.get('job_id', 'Job'),
            'user': job_data['user'],
            'command': job_data['command'],
            'gpu_required': job_data['gpu_count'],
            'priority': job_data['priority'],
        }
        
        # Manually add to queue (simulating what should happen)
        job = {
            'id': job_data['job_id'],
            'name': job_data['job_id'],
            'command': job_data['command'],
            'gpu_required': job_data['gpu_count'],
            'priority': job_data['priority'],
            'user': job_data['user'],
            'status': 'SUBMITTED',
        }
        
        priority_score = scheduler.policy.calculate_priority(job, {})
        scheduler.job_queue.put((priority_score, job_data['job_id'], job))
        
    print(f"✓ Added {len(queued_jobs)} jobs to queue")
    print(f"  - Queue size now: {scheduler.job_queue.qsize()}")

# Start scheduler
print("\n[5] Starting scheduler...")
scheduler.start()
print("✓ Scheduler started")

# Watch for 30 seconds
print("\n[6] Monitoring scheduler for 30 seconds...")
for i in range(30):
    time.sleep(1)
    
    if i % 5 == 0:
        print(f"\n  --- After {i} seconds ---")
        print(f"  Queue size: {scheduler.job_queue.qsize()}")
        print(f"  Running jobs: {len(scheduler.running_jobs)}")
        
        if scheduler.running_jobs:
            for job_id, job in scheduler.running_jobs.items():
                print(f"    ✓ {job_id}: {job['status']}")
        else:
            print("    ⚠ No running jobs yet")
        
        # Check GPU status
        gpus = monitor.get_all_gpus()
        for gpu in gpus:
            print(f"  GPU {gpu.gpu_id}: {gpu.utilization:.1f}% utilized")

# Stop
print("\n[7] Stopping scheduler...")
scheduler.stop()
monitor.stop()
print("✓ Done")

print("\n" + "=" * 70)
print("DIAGNOSIS COMPLETE")
print("=" * 70)
