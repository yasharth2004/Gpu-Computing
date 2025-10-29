"""Priority-based scheduling policy."""
from typing import List, Optional
from scheduler.policies.base import SchedulingPolicy
from scheduler.queue import Job


class PriorityPolicy(SchedulingPolicy):
    """Priority-based scheduling policy.
    
    Jobs are scheduled based on priority (higher priority first).
    Within same priority, FIFO ordering is used.
    Supports preemption of lower priority jobs.
    """
    
    def __init__(self, config: Optional[dict] = None):
        """Initialize priority policy.
        
        Args:
            config: Policy configuration
                - enable_preemption: Whether to allow preemption (default: True)
                - priority_threshold: Minimum priority difference for preemption (default: 2)
        """
        super().__init__(config)
        self.enable_preemption = self.config.get('enable_preemption', True)
        self.priority_threshold = self.config.get('priority_threshold', 2)
    
    def select_next_job(self, queue: List[Job], available_gpus: List[int]) -> Optional[Job]:
        """Select next job to run from queue.
        
        Selects the highest priority job that can fit on available GPUs.
        
        Args:
            queue: List of queued jobs
            available_gpus: List of available GPU IDs
            
        Returns:
            Selected job or None if no job can be scheduled
        """
        if not queue or not available_gpus:
            return None
        
        # Sort by priority (highest first), then submit time (earliest first)
        sorted_queue = sorted(queue, key=lambda j: (-j.priority, j.submit_time))
        
        # Find first job that fits
        for job in sorted_queue:
            if self.can_schedule(job, available_gpus):
                return job
        
        return None
    
    def should_preempt(self, running_jobs: List[Job], queued_jobs: List[Job]) -> Optional[Job]:
        """Determine if a running job should be preempted.
        
        Preempts lowest priority running job if:
        1. There's a queued job with significantly higher priority
        2. Preemption is enabled
        3. Priority difference meets threshold
        
        Args:
            running_jobs: List of currently running jobs
            queued_jobs: List of queued jobs
            
        Returns:
            Job to preempt or None
        """
        if not self.enable_preemption or not running_jobs or not queued_jobs:
            return None
        
        # Find highest priority queued job
        highest_queued = max(queued_jobs, key=lambda j: j.priority)
        
        # Find lowest priority running job
        lowest_running = min(running_jobs, key=lambda j: j.priority)
        
        # Preempt if priority difference is significant
        if (highest_queued.priority - lowest_running.priority) >= self.priority_threshold:
            return lowest_running
        
        return None
