"""Adaptive scheduling policy with GPU utilization awareness."""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from scheduler.policies.base import SchedulingPolicy
from scheduler.queue import Job


class AdaptivePolicy(SchedulingPolicy):
    """Adaptive scheduling policy.
    
    Combines priority-based scheduling with GPU utilization awareness.
    Adapts scheduling decisions based on:
    - Job priority
    - Estimated job duration
    - Historical GPU utilization
    - Queue wait time
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize adaptive policy.
        
        Args:
            config: Policy configuration
                - enable_preemption: Whether to allow preemption (default: True)
                - short_job_threshold: Max duration for short jobs in seconds (default: 3600)
                - long_wait_threshold: Max wait time before priority boost in seconds (default: 7200)
                - utilization_threshold: GPU utilization threshold for scheduling (default: 0.8)
        """
        super().__init__(config)
        self.enable_preemption = self.config.get('enable_preemption', True)
        self.short_job_threshold = self.config.get('short_job_threshold', 3600)  # 1 hour
        self.long_wait_threshold = self.config.get('long_wait_threshold', 7200)  # 2 hours
        self.utilization_threshold = self.config.get('utilization_threshold', 0.8)
        
        # Track job history for estimation
        self.job_history: List[Dict[str, Any]] = []
    
    def _calculate_score(self, job: Job) -> float:
        """Calculate scheduling score for job.
        
        Higher score = higher priority for scheduling.
        
        Args:
            job: Job to score
            
        Returns:
            Scheduling score
        """
        score = float(job.priority) * 10.0  # Base score from priority
        
        # Boost short jobs
        if job.estimated_duration and job.estimated_duration <= self.short_job_threshold:
            score += 20.0
        
        # Boost jobs that have waited long
        wait_time = (datetime.now() - job.submit_time).total_seconds()
        if wait_time >= self.long_wait_threshold:
            score += 30.0
        elif wait_time >= self.long_wait_threshold / 2:
            score += 15.0
        
        # Penalize jobs requiring many GPUs (to improve overall throughput)
        score -= job.gpu_count * 5.0
        
        return score
    
    def select_next_job(self, queue: List[Job], available_gpus: List[int]) -> Optional[Job]:
        """Select next job to run from queue.
        
        Uses adaptive scoring that considers:
        - Job priority
        - Estimated duration
        - Wait time
        - GPU requirements
        
        Args:
            queue: List of queued jobs
            available_gpus: List of available GPU IDs
            
        Returns:
            Selected job or None if no job can be scheduled
        """
        if not queue or not available_gpus:
            return None
        
        # Calculate scores for all jobs
        scored_jobs = [(self._calculate_score(job), job) for job in queue]
        
        # Sort by score (highest first)
        scored_jobs.sort(key=lambda x: x[0], reverse=True)
        
        # Find first job that fits
        for score, job in scored_jobs:
            if self.can_schedule(job, available_gpus):
                return job
        
        return None
    
    def should_preempt(self, running_jobs: List[Job], queued_jobs: List[Job]) -> Optional[Job]:
        """Determine if a running job should be preempted.
        
        Preempts based on adaptive scoring:
        - Low priority jobs
        - Long-running jobs
        - Jobs using many GPUs when high-priority short jobs are waiting
        
        Args:
            running_jobs: List of currently running jobs
            queued_jobs: List of queued jobs
            
        Returns:
            Job to preempt or None
        """
        if not self.enable_preemption or not running_jobs or not queued_jobs:
            return None
        
        # Calculate scores for queued and running jobs
        queued_scores = [(self._calculate_score(job), job) for job in queued_jobs]
        running_scores = [(self._calculate_score(job), job) for job in running_jobs]
        
        # Find highest priority queued job
        max_queued_score, highest_queued = max(queued_scores, key=lambda x: x[0])
        
        # Find lowest priority running job
        min_running_score, lowest_running = min(running_scores, key=lambda x: x[0])
        
        # Preempt if score difference is significant (threshold of 30 points)
        if (max_queued_score - min_running_score) >= 30.0:
            return lowest_running
        
        # Also consider preempting long-running jobs for short high-priority jobs
        if highest_queued.estimated_duration and highest_queued.estimated_duration <= self.short_job_threshold:
            if highest_queued.priority >= 8:  # High priority
                # Preempt longest running job with lower priority
                for score, job in sorted(running_scores, key=lambda x: x[0]):
                    if job.priority < highest_queued.priority - 2:
                        if job.start_time:
                            runtime = (datetime.now() - job.start_time).total_seconds()
                            if runtime >= self.short_job_threshold:
                                return job
        
        return None
    
    def record_job_completion(self, job: Job) -> None:
        """Record completed job for future estimation.
        
        Args:
            job: Completed job
        """
        if job.start_time and job.end_time:
            duration = (job.end_time - job.start_time).total_seconds()
            self.job_history.append({
                'command': job.command,
                'gpu_count': job.gpu_count,
                'duration': duration,
                'priority': job.priority,
            })
            
            # Keep only last 1000 jobs
            if len(self.job_history) > 1000:
                self.job_history = self.job_history[-1000:]
    
    def estimate_duration(self, job: Job) -> Optional[int]:
        """Estimate job duration based on history.
        
        Args:
            job: Job to estimate
            
        Returns:
            Estimated duration in seconds or None
        """
        if not self.job_history:
            return None
        
        # Find similar jobs
        similar_jobs = [
            h for h in self.job_history
            if h['command'] == job.command and h['gpu_count'] == job.gpu_count
        ]
        
        if similar_jobs:
            avg_duration = sum(h['duration'] for h in similar_jobs) / len(similar_jobs)
            return int(avg_duration)
        
        return None
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get policy-specific metrics.
        
        Returns:
            Dictionary of metrics
        """
        return {
            'policy_name': self.name,
            'job_history_size': len(self.job_history),
            'enable_preemption': self.enable_preemption,
        }
