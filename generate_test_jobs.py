#!/usr/bin/env python3
"""Generate a few test jobs for the GPU scheduler via API."""
import requests
import time

API_URL = "http://127.0.0.1:5000/api/jobs"

# Generate 3 test jobs
job_configs = [
    {"user": "alice", "gpu_count": 1, "priority": 5, "estimated_duration": 15, "command": f"C:\\Users\\princ\\anaconda3\\python.exe experiments/quick_demo.py", "name": "Test Job 1"},
    {"user": "bob", "gpu_count": 1, "priority": 6, "estimated_duration": 20, "command": f"C:\\Users\\princ\\anaconda3\\python.exe experiments/quick_demo.py", "name": "Test Job 2"},
    {"user": "charlie", "gpu_count": 1, "priority": 4, "estimated_duration": 18, "command": f"C:\\Users\\princ\\anaconda3\\python.exe experiments/quick_demo.py", "name": "Test Job 3"},
]

print("Creating test jobs...")
created_jobs = []
for job in job_configs:
    try:
        response = requests.post(API_URL, json=job, timeout=5)
        if response.status_code == 201:
            job_data = response.json()
            print(f"✅ Created job {job_data.get('job_id')} ({job.get('name')})")
            created_jobs.append(job_data)
        else:
            print(f"❌ Failed to create job: {response.status_code} {response.text}")
    except Exception as e:
        print(f"❌ Error creating job: {e}")

print(f"\n🎉 Created {len(created_jobs)} jobs!")
print("\nWait a moment for jobs to be scheduled and run...")
time.sleep(3)

# Fetch job statuses
print("\nFetching job statuses:")
for job in created_jobs:
    try:
        job_id = job.get('job_id')
        response = requests.get(f"{API_URL}/{job_id}", timeout=5)
        if response.status_code == 200:
            job_data = response.json()
            print(f"  {job_id}: {job_data.get('status')}")
        else:
            print(f"  {job_id}: (fetch failed)")
    except Exception as e:
        print(f"  {job_id}: (error: {e})")
