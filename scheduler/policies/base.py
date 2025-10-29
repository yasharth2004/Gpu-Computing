"""Base scheduling policy interface."""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from scheduler.queue import Job


class SchedulingPolicy(ABC):
    """Abstract base class for scheduling policies."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize scheduling policy.
        
        Args:
            config: Policy configuration
        """
        self.config = config or {}
        self.name = self.__class__.__name__
    
    @abstractmethod
    def select_next_job(self, queue: List[Job], available_gpus: List[int]) -> Optional[Job]:
        """Select next job to run from queue.
        
        Args:
            queue: List of queued jobs
            available_gpus: List of available GPU IDs
            
        Returns:
            Selected job or None if no job can be scheduled
        """
        pass
    
    @abstractmethod
    def should_preempt(self, running_jobs: List[Job], queued_jobs: List[Job]) -> Optional[Job]:
        """Determine if a running job should be preempted.
        
        Args:
            running_jobs: List of currently running jobs
            queued_jobs: List of queued jobs
            
        Returns:
            Job to preempt or None
        """
        pass
    
    def can_schedule(self, job: Job, available_gpus: List[int]) -> bool:
        """Check if job can be scheduled with available GPUs.
        
        Args:
            job: Job to check
            available_gpus: List of available GPU IDs
            
        Returns:
            True if job can be scheduled
        """
        return len(available_gpus) >= job.gpu_count
    
    def allocate_gpus(self, job: Job, available_gpus: List[int]) -> List[int]:
        """Allocate GPUs to job.
        
        Args:
            job: Job to allocate GPUs for
            available_gpus: List of available GPU IDs
            
        Returns:
            List of allocated GPU IDs
        """
        if not self.can_schedule(job, available_gpus):
            return []
        return available_gpus[:job.gpu_count]
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get policy-specific metrics.
        
        Returns:
            Dictionary of metrics
        """
        return {
            'policy_name': self.name,
        }
    
    def __repr__(self) -> str:
        """String representation."""
        return f"{self.name}()"
