"""Fairness-aware scheduling policy."""
from typing import List, Optional, Dict, Any
from collections import defaultdict
from datetime import datetime
from scheduler.policies.base import SchedulingPolicy
from scheduler.queue import Job


class FairnessPolicy(SchedulingPolicy):
    """Fairness-aware scheduling policy.
    
    Ensures fair GPU time allocation across users.
    Uses Dominant Resource Fairness (DRF) inspired approach.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize fairness policy.
        
        Args:
            config: Policy configuration
                - enable_preemption: Whether to allow preemption (default: True)
                - max_gpu_hours_per_user: Max GPU hours per user (default: None)
                - fairness_window: Time window for fairness calculation in seconds (default: 86400)
        """
        super().__init__(config)
        self.enable_preemption = self.config.get('enable_preemption', True)
        self.max_gpu_hours_per_user = self.config.get('max_gpu_hours_per_user')
        self.fairness_window = self.config.get('fairness_window', 86400)  # 24 hours
        
        # Track GPU time per user
        self.user_gpu_time: Dict[str, float] = defaultdict(float)
        self.user_job_count: Dict[str, int] = defaultdict(int)
    
    def _calculate_user_share(self, user: str) -> float:
        """Calculate current GPU time share for user.
        
        Args:
            user: Username
            
        Returns:
            GPU time in seconds
        """
        return self.user_gpu_time.get(user, 0.0)
    
    def _calculate_fairness_score(self, job: Job) -> float:
        """Calculate fairness score for job.
        
        Lower score = more deserving of resources (fairer).
        
        Args:
            job: Job to score
            
        Returns:
            Fairness score
        """
        user_share = self._calculate_user_share(job.user)
        user_jobs = self.user_job_count.get(job.user, 0)
        
        # Base score on user's current GPU time usage
        score = user_share
        
        # Penalize users with many running jobs
        score += user_jobs * 1000.0
        
        # Consider job priority (but less weight than user fairness)
        score -= job.priority * 100.0
        
        # Consider wait time
        wait_time = (datetime.now() - job.submit_time).total_seconds()
        score -= wait_time / 10.0
        
        return score
    
    def select_next_job(self, queue: List[Job], available_gpus: List[int]) -> Optional[Job]:
        """Select next job to run from queue.
        
        Selects job from user with least GPU time allocation.
        
        Args:
            queue: List of queued jobs
            available_gpus: List of available GPU IDs
            
        Returns:
            Selected job or None if no job can be scheduled
        """
        if not queue or not available_gpus:
            return None
        
        # Calculate fairness scores
        scored_jobs = [(self._calculate_fairness_score(job), job) for job in queue]
        
        # Sort by score (lowest first = most deserving)
        scored_jobs.sort(key=lambda x: x[0])
        
        # Find first job that fits
        for score, job in scored_jobs:
            if self.can_schedule(job, available_gpus):
                # Check if user has exceeded quota
                if self.max_gpu_hours_per_user:
                    user_hours = self.user_gpu_time.get(job.user, 0.0) / 3600.0
                    if user_hours >= self.max_gpu_hours_per_user:
                        continue
                return job
        
        return None
    
    def should_preempt(self, running_jobs: List[Job], queued_jobs: List[Job]) -> Optional[Job]:
        """Determine if a running job should be preempted.
        
        Preempts jobs from users with high GPU time allocation
        to make room for users with low allocation.
        
        Args:
            running_jobs: List of currently running jobs
            queued_jobs: List of queued jobs
            
        Returns:
            Job to preempt or None
        """
        if not self.enable_preemption or not running_jobs or not queued_jobs:
            return None
        
        # Calculate scores for all jobs
        queued_scores = [(self._calculate_fairness_score(job), job) for job in queued_jobs]
        running_scores = [(self._calculate_fairness_score(job), job) for job in running_jobs]
        
        # Find most deserving queued job
        min_queued_score, most_deserving = min(queued_scores, key=lambda x: x[0])
        
        # Find least deserving running job
        max_running_score, least_deserving = max(running_scores, key=lambda x: x[0])
        
        # Preempt if there's significant unfairness (score difference > 5000)
        if (max_running_score - min_queued_score) >= 5000.0:
            return least_deserving
        
        return None
    
    def update_user_time(self, user: str, gpu_count: int, duration: float) -> None:
        """Update GPU time for user.
        
        Args:
            user: Username
            gpu_count: Number of GPUs used
            duration: Duration in seconds
        """
        gpu_time = gpu_count * duration
        self.user_gpu_time[user] += gpu_time
    
    def increment_user_job_count(self, user: str) -> None:
        """Increment running job count for user.
        
        Args:
            user: Username
        """
        self.user_job_count[user] += 1
    
    def decrement_user_job_count(self, user: str) -> None:
        """Decrement running job count for user.
        
        Args:
            user: Username
        """
        self.user_job_count[user] = max(0, self.user_job_count[user] - 1)
    
    def reset_user_stats(self, user: Optional[str] = None) -> None:
        """Reset user statistics.
        
        Args:
            user: Username or None to reset all users
        """
        if user:
            self.user_gpu_time[user] = 0.0
            self.user_job_count[user] = 0
        else:
            self.user_gpu_time.clear()
            self.user_job_count.clear()
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get policy-specific metrics.
        
        Returns:
            Dictionary of metrics
        """
        return {
            'policy_name': self.name,
            'total_users': len(self.user_gpu_time),
            'user_gpu_time': dict(self.user_gpu_time),
            'user_job_count': dict(self.user_job_count),
        }
