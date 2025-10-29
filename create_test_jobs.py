"""Quick script to create test jobs via API."""
import requests
import json

# API endpoint
base_url = "http://127.0.0.1:5000"

# Create 3 test jobs
jobs_to_create = [
    {
        "user": "alice",
        "command": "python experiments/quick_demo.py",
        "gpu_count": 1,
        "priority": 5,
        "estimated_duration": 15
    },
    {
        "user": "bob", 
        "command": "python experiments/quick_demo.py",
        "gpu_count": 1,
        "priority": 7,
        "estimated_duration": 20
    },
    {
        "user": "charlie",
        "command": "python experiments/quick_demo.py", 
        "gpu_count": 1,
        "priority": 3,
        "estimated_duration": 18
    }
]

print("Creating test jobs...")
for i, job_data in enumerate(jobs_to_create, 1):
    try:
        response = requests.post(f"{base_url}/api/jobs", json=job_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Job {i} created: {result.get('job_id', 'unknown')}")
        else:
            print(f"❌ Job {i} failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Job {i} error: {e}")

print("\nFetching all jobs...")
try:
    response = requests.get(f"{base_url}/api/jobs")
    if response.status_code == 200:
        jobs = response.json()
        print(f"Total jobs in system: {len(jobs)}")
        for job in jobs:
            print(f"  - {job.get('job_id')}: {job.get('status')} (user: {job.get('user')})")
    else:
        print(f"Failed to fetch jobs: {response.status_code}")
except Exception as e:
    print(f"Error fetching jobs: {e}")
