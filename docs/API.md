# API Documentation

## GPU Job Scheduler REST API

### Base URL
```
http://localhost:5000/api
```

## Endpoints

### Jobs

#### Submit Job
```
POST /api/jobs
```

**Request Body:**
```json
{
  "job_id": "job-abc123",  // Optional, auto-generated if not provided
  "user": "alice",
  "command": "python train.py --batch-size 64",
  "gpu_count": 2,
  "priority": 7,
  "estimated_duration": 3600  // Optional, in seconds
}
```

**Response:** `201 Created`
```json
{
  "job_id": "job-abc123",
  "user": "alice",
  "command": "python train.py --batch-size 64",
  "gpu_count": 2,
  "priority": 7,
  "status": "queued",
  "submit_time": "2025-10-03T10:30:00",
  "start_time": null,
  "end_time": null
}
```

#### List Jobs
```
GET /api/jobs?user=alice&status=running&limit=20
```

**Query Parameters:**
- `user` (optional): Filter by username
- `status` (optional): Filter by status (queued, running, paused, completed, failed, cancelled)
- `limit` (optional): Maximum number of results (default: 100)

**Response:** `200 OK`
```json
[
  {
    "job_id": "job-abc123",
    "user": "alice",
    "command": "python train.py",
    "status": "running",
    "gpu_count": 2,
    "priority": 7,
    "submit_time": "2025-10-03T10:30:00",
    "start_time": "2025-10-03T10:31:00"
  }
]
```

#### Get Job Details
```
GET /api/jobs/<job_id>
```

**Response:** `200 OK`
```json
{
  "job_id": "job-abc123",
  "user": "alice",
  "command": "python train.py --batch-size 64",
  "gpu_count": 2,
  "gpu_ids": [0, 1],
  "priority": 7,
  "status": "running",
  "process_id": 12345,
  "submit_time": "2025-10-03T10:30:00",
  "start_time": "2025-10-03T10:31:00",
  "end_time": null,
  "metadata": {}
}
```

#### Pause Job
```
POST /api/jobs/<job_id>/pause
```

**Response:** `200 OK`
```json
{
  "job_id": "job-abc123",
  "status": "paused",
  "message": "Job paused successfully"
}
```

#### Resume Job
```
POST /api/jobs/<job_id>/resume
```

**Response:** `200 OK`
```json
{
  "job_id": "job-abc123",
  "status": "running",
  "message": "Job resumed successfully"
}
```

#### Cancel Job
```
POST /api/jobs/<job_id>/cancel?force=false
```

**Query Parameters:**
- `force` (optional): Force kill without graceful shutdown (default: false)

**Response:** `200 OK`
```json
{
  "job_id": "job-abc123",
  "status": "cancelled",
  "message": "Job cancelled successfully"
}
```

### GPUs

#### List GPUs
```
GET /api/gpus
```

**Response:** `200 OK`
```json
[
  {
    "gpu_id": 0,
    "name": "NVIDIA GeForce RTX 3090",
    "total_memory": 25769803776,
    "free_memory": 20000000000,
    "used_memory": 5769803776,
    "memory_utilization": 22.4,
    "utilization": 45.2,
    "temperature": 65,
    "power_usage": 250.5,
    "available": true,
    "processes": []
  }
]
```

#### Get GPU Details
```
GET /api/gpus/<gpu_id>
```

**Response:** `200 OK`
```json
{
  "gpu_id": 0,
  "name": "NVIDIA GeForce RTX 3090",
  "total_memory": 25769803776,
  "free_memory": 20000000000,
  "used_memory": 5769803776,
  "memory_utilization": 22.4,
  "utilization": 45.2,
  "temperature": 65,
  "power_usage": 250.5,
  "available": true,
  "processes": [
    {
      "pid": 12345,
      "used_memory": 5769803776
    }
  ]
}
```

### Metrics

#### Get Metrics
```
GET /api/metrics?type=gpu&name=utilization&job_id=job-abc123&limit=1000
```

**Query Parameters:**
- `type` (optional): Metric type (gpu, job, scheduler)
- `name` (optional): Metric name
- `job_id` (optional): Filter by job ID
- `gpu_id` (optional): Filter by GPU ID
- `limit` (optional): Maximum results (default: 1000)

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "timestamp": "2025-10-03T10:30:00",
    "metric_type": "gpu",
    "metric_name": "utilization",
    "value": 75.5,
    "gpu_id": 0,
    "metadata": null
  }
]
```

### Statistics

#### Get System Statistics
```
GET /api/stats
```

**Response:** `200 OK`
```json
{
  "jobs": {
    "total_jobs": 150,
    "status_counts": {
      "queued": 10,
      "running": 5,
      "completed": 120,
      "failed": 10,
      "cancelled": 5
    },
    "user_counts": {
      "alice": 75,
      "bob": 50,
      "charlie": 25
    }
  },
  "gpus": {
    "gpu_count": 4,
    "total_memory": 103079215104,
    "used_memory": 25769803776,
    "avg_utilization": 45.2,
    "avg_temperature": 65
  },
  "scheduler": {
    "policy": "AdaptivePolicy",
    "running": true
  }
}
```

### Health Check

#### Health Status
```
GET /api/health
```

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "scheduler_running": true,
  "gpu_monitoring": true
}
```

## Error Responses

All errors follow this format:

```json
{
  "error": "Error message description"
}
```

**Common HTTP Status Codes:**
- `200 OK`: Success
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Rate Limiting

Currently no rate limiting is enforced. For production use, consider implementing rate limiting based on your requirements.

## Authentication

Current version does not implement authentication. For production deployment:
- Add API key authentication
- Implement user authentication
- Use HTTPS for secure communication

## Webhooks (Future)

Future versions may support webhooks for:
- Job state changes
- GPU availability notifications
- System alerts
