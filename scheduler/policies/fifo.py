"""First-In-First-Out (FIFO) scheduling policy."""
from typing import List, Optional, Dict, Any
from scheduler.policies.base import SchedulingPolicy
from scheduler.queue import Job


class FIFOPolicy(SchedulingPolicy):
    """First-In-First-Out scheduling policy.
    
    Jobs are scheduled in the order they arrive (submit_time).
    No preemption is performed.
    """
    
    def select_next_job(self, queue: List[Job], available_gpus: List[int]) -> Optional[Job]:
        """Select next job to run from queue.
        
        Selects the earliest submitted job that can fit on available GPUs.
        
        Args:
            queue: List of queued jobs
            available_gpus: List of available GPU IDs
            
        Returns:
            Selected job or None if no job can be scheduled
        """
        if not queue or not available_gpus:
            return None
        
        # Sort by submit time (earliest first)
        sorted_queue = sorted(queue, key=lambda j: j.submit_time)
        
        # Find first job that fits
        for job in sorted_queue:
            if self.can_schedule(job, available_gpus):
                return job
        
        return None
    
    def should_preempt(self, running_jobs: List[Job], queued_jobs: List[Job]) -> Optional[Job]:
        """Determine if a running job should be preempted.
        
        FIFO policy does not support preemption.
        
        Args:
            running_jobs: List of currently running jobs
            queued_jobs: List of queued jobs
            
        Returns:
            None (no preemption in FIFO)
        """
        return None
    
    def calculate_priority(self, job: Dict[str, Any], system_state: Dict[str, Any]) -> float:
        """Calculate priority for job (used for queue ordering).
        
        For FIFO, priority is based on submission time only.
        Earlier jobs get lower priority scores (to sort ascending).
        
        Args:
            job: Job dictionary with 'submitted_at' field
            system_state: Current system state (unused in FIFO)
            
        Returns:
            Priority score (negative timestamp for FIFO ordering)
        """
        # Use negative timestamp so earlier jobs have lower (better) priority scores
        # This ensures FIFO ordering in priority queue
        import time
        from datetime import datetime
        
        if 'submitted_at' in job:
            submitted_at = job['submitted_at']
            if isinstance(submitted_at, datetime):
                return -submitted_at.timestamp()
            return -time.time()
        
        return -time.time()
