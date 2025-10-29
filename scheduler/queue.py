"""Job queue implementation for GPU Job Scheduler."""
import heapq
import threading
from typing import List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class Job:
    """Job representation."""
    
    job_id: str
    user: str
    command: str
    gpu_count: int = 1
    priority: int = 5
    status: str = "queued"  # queued, running, paused, completed, failed, cancelled
    submit_time: datetime = field(default_factory=datetime.now)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    estimated_duration: Optional[int] = None  # seconds
    checkpoint_path: Optional[str] = None
    process_id: Optional[int] = None
    gpu_ids: List[int] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __lt__(self, other):
        """Compare jobs by priority (higher priority first) and submit time."""
        if self.priority != other.priority:
            return self.priority > other.priority  # Higher priority first
        return self.submit_time < other.submit_time  # Earlier submission first
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert job to dictionary."""
        return {
            'job_id': self.job_id,
            'user': self.user,
            'command': self.command,
            'gpu_count': self.gpu_count,
            'priority': self.priority,
            'status': self.status,
            'submit_time': self.submit_time.isoformat(),
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'estimated_duration': self.estimated_duration,
            'checkpoint_path': self.checkpoint_path,
            'process_id': self.process_id,
            'gpu_ids': self.gpu_ids,
            'metadata': self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Job':
        """Create job from dictionary."""
        data = data.copy()
        if 'submit_time' in data and isinstance(data['submit_time'], str):
            data['submit_time'] = datetime.fromisoformat(data['submit_time'])
        if 'start_time' in data and data['start_time']:
            data['start_time'] = datetime.fromisoformat(data['start_time'])
        if 'end_time' in data and data['end_time']:
            data['end_time'] = datetime.fromisoformat(data['end_time'])
        return cls(**data)


class JobQueue:
    """Thread-safe priority queue for jobs."""
    
    def __init__(self):
        """Initialize job queue."""
        self._queue: List[Job] = []
        self._lock = threading.Lock()
        self._jobs_dict: Dict[str, Job] = {}  # job_id -> Job
    
    def put(self, job: Job) -> None:
        """Add job to queue.
        
        Args:
            job: Job to add
        """
        with self._lock:
            heapq.heappush(self._queue, job)
            self._jobs_dict[job.job_id] = job
    
    def get(self) -> Optional[Job]:
        """Get highest priority job from queue.
        
        Returns:
            Job or None if queue is empty
        """
        with self._lock:
            if self._queue:
                job = heapq.heappop(self._queue)
                return job
            return None
    
    def peek(self) -> Optional[Job]:
        """Peek at highest priority job without removing it.
        
        Returns:
            Job or None if queue is empty
        """
        with self._lock:
            if self._queue:
                return self._queue[0]
            return None
    
    def remove(self, job_id: str) -> Optional[Job]:
        """Remove job from queue by ID.
        
        Args:
            job_id: Job ID
            
        Returns:
            Removed job or None if not found
        """
        with self._lock:
            if job_id in self._jobs_dict:
                job = self._jobs_dict[job_id]
                self._queue.remove(job)
                heapq.heapify(self._queue)
                del self._jobs_dict[job_id]
                return job
            return None
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID without removing it.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job or None if not found
        """
        with self._lock:
            return self._jobs_dict.get(job_id)
    
    def get_all_jobs(self) -> List[Job]:
        """Get all jobs in queue.
        
        Returns:
            List of jobs
        """
        with self._lock:
            return sorted(self._queue)
    
    def get_jobs_by_user(self, user: str) -> List[Job]:
        """Get all jobs for a specific user.
        
        Args:
            user: Username
            
        Returns:
            List of jobs
        """
        with self._lock:
            return [job for job in self._queue if job.user == user]
    
    def get_jobs_by_status(self, status: str) -> List[Job]:
        """Get all jobs with specific status.
        
        Args:
            status: Job status
            
        Returns:
            List of jobs
        """
        with self._lock:
            return [job for job in self._jobs_dict.values() if job.status == status]
    
    def size(self) -> int:
        """Get queue size.
        
        Returns:
            Number of jobs in queue
        """
        with self._lock:
            return len(self._queue)
    
    def is_empty(self) -> bool:
        """Check if queue is empty.
        
        Returns:
            True if queue is empty
        """
        with self._lock:
            return len(self._queue) == 0
    
    def clear(self) -> None:
        """Clear all jobs from queue."""
        with self._lock:
            self._queue.clear()
            self._jobs_dict.clear()
    
    def __len__(self) -> int:
        """Get queue size."""
        return self.size()
    
    def __repr__(self) -> str:
        """String representation."""
        return f"JobQueue(size={self.size()})"
