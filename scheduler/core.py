"""
Core Scheduler Implementation

Coordinates job queue, GPU monitoring, and job execution.
"""

import threading
import time
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from queue import PriorityQueue

from scheduler.policies.base import SchedulingPolicy
from scheduler.policies.fifo import FIFOPolicy
from monitoring.gpu_monitor import GPUMonitor
from execution.job_manager import JobManager
from storage.database import Database

logger = logging.getLogger(__name__)


class GPUScheduler:
    """Main scheduler coordinating all components."""
    
    def __init__(self, policy: Optional[SchedulingPolicy] = None, config: Optional[Dict] = None):
        """
        Initialize GPU Scheduler.
        
        Args:
            policy: Scheduling policy to use (defaults to FIFO)
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.policy = policy or FIFOPolicy()
        
        # Initialize components
        self.gpu_monitor = GPUMonitor(
            monitor_interval=self.config['monitoring']['gpu_poll_interval_seconds']
        )
        self.job_manager = JobManager(checkpoint_dir=self.config['storage'].get('checkpoint_dir', 'checkpoints'))
        self.database = Database(self.config['storage']['database_path'])
        
        # Job queue and state
        self.job_queue = PriorityQueue()
        self.running_jobs: Dict[str, Any] = {}
        self.completed_jobs: List[Dict] = []
        
        # Threading
        self._running = False
        self._scheduler_thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        
        logger.info(f"Initialized GPU Scheduler with {self.policy.__class__.__name__}")
    
    def _default_config(self) -> Dict:
        """Return default configuration."""
        return {
            'scheduler': {
                'default_policy': 'fifo',
                'max_queue_size': 1000,
                'job_timeout_hours': 24,
                'checkpoint_interval_minutes': 15
            },
            'monitoring': {
                'gpu_poll_interval_seconds': 1,
                'metrics_retention_days': 30,
                'enable_power_monitoring': True
            },
            'storage': {
                'database_path': '~/.gpu_scheduler/jobs.db'
            }
        }
    
    def submit_job(self, job_spec: Dict[str, Any]) -> str:
        """
        Submit a new job to the scheduler.
        
        Args:
            job_spec: Job specification dictionary containing:
                - name: Job name
                - command: Command to execute
                - gpu_required: Number of GPUs needed
                - priority: Job priority (1-10)
                - checkpoint_enabled: Whether to enable checkpointing
        
        Returns:
            job_id: Unique job identifier
        """
        print(f"[SUBMIT_JOB] Called with job_spec: {job_spec}")
        with self._lock:
            # Generate job ID
            job_id = self._generate_job_id()
            
            # Create job record
            job = {
                'id': job_id,
                'name': job_spec.get('name', f'Job-{job_id}'),
                'command': job_spec['command'],
                'gpu_required': job_spec.get('gpu_required', 1),
                'memory_gb': job_spec.get('memory_gb', 8),
                'priority': job_spec.get('priority', 5),
                'checkpoint_enabled': job_spec.get('checkpoint_enabled', False),
                'max_runtime_hours': job_spec.get('max_runtime_hours', 24),
                'working_dir': job_spec.get('working_dir', '.'),
                'status': 'queued',
                'submitted_at': datetime.now(),
                'user': job_spec.get('user', 'default')
            }
            
            # Calculate priority score
            priority_score = self.policy.calculate_priority(job, {})
            
            # Add to queue
            self.job_queue.put((priority_score, job_id, job))
            
            # Store in database
            # Create a Job object from the dict for database storage
            print(f"[DEBUG] About to save job {job_id} to database")
            print(f"[DEBUG] Database object: {self.database}")
            try:
                from scheduler.queue import Job
                print(f"[DEBUG] Creating Job object for {job_id}")
                job_obj = Job(
                    job_id=job_id,
                    user=job['user'],
                    command=job['command'],
                    gpu_count=job['gpu_required'],
                    priority=job['priority'],
                    status='queued',
                    submit_time=job['submitted_at'],
                    estimated_duration=int(job['max_runtime_hours'] * 3600),
                    gpu_ids=[],
                    metadata={}
                )
                print(f"[DEBUG] Job object created: {job_obj}")
                print(f"[DEBUG] Calling database.save_job()")
                self.database.save_job(job_obj)
                print(f"[DEBUG] ✓ Job {job_id} saved to database successfully")
                logger.info(f"✓ Job {job_id} saved to database")
            except Exception as e:
                print(f"[DEBUG] ✗ EXCEPTION while saving job {job_id}: {e}")
                logger.error(f"✗ Failed to save job {job_id} to database: {e}")
                import traceback
                traceback.print_exc()
            
            logger.info(f"Submitted job {job_id}: {job['name']}")
            return job_id
    
    def get_job_status(self, job_id: str) -> Dict[str, Any]:
        """Get status of a specific job."""
        with self._lock:
            # Check running jobs
            if job_id in self.running_jobs:
                return self.running_jobs[job_id]
            
            # Check database
            job = self.database.get_job(job_id)
            if job:
                return job
            
            raise ValueError(f"Job {job_id} not found")
    
    def get_queue_status(self) -> Dict[str, Any]:
        """Get current queue status."""
        with self._lock:
            gpu_status = self.gpu_monitor.get_status()
            
            return {
                'queued': self.job_queue.qsize(),
                'running': len(self.running_jobs),
                'completed': len(self.completed_jobs),
                'gpus': gpu_status,
                'policy': self.policy.__class__.__name__,
                'timestamp': datetime.now().isoformat()
            }
    
    def pause_job(self, job_id: str) -> bool:
        """Pause a running job."""
        with self._lock:
            if job_id not in self.running_jobs:
                raise ValueError(f"Job {job_id} is not running")
            
            success = self.job_manager.pause_job(job_id)
            if success:
                self.running_jobs[job_id]['status'] = 'paused'
                self.database.update_job_status(job_id, 'paused')
                logger.info(f"Paused job {job_id}")
            else:
                raise ValueError("Pause failed. This feature is not supported on Windows.")
            
            return success
    
    def resume_job(self, job_id: str) -> bool:
        """Resume a paused job."""
        with self._lock:
            if job_id not in self.running_jobs:
                raise ValueError(f"Job {job_id} is not running/paused")
            
            success = self.job_manager.resume_job(job_id)
            if success:
                self.running_jobs[job_id]['status'] = 'running'
                self.database.update_job_status(job_id, 'running')
                logger.info(f"Resumed job {job_id}")
            else:
                raise ValueError("Resume failed. This feature is not supported on Windows.")
            
            return success
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel a job and delete it from the database."""
        with self._lock:
            # Check if job is running
            if job_id in self.running_jobs:
                success = self.job_manager.cancel_job(job_id)
                if success:
                    # Delete the job from database instead of marking as cancelled
                    self.database.delete_job(job_id)
                    del self.running_jobs[job_id]
                    logger.info(f"Cancelled and deleted running job {job_id}")
                return success
            else:
                # Try to remove from queue
                try:
                    # Check if job exists in database
                    job = self.database.get_job(job_id)
                    if job and job.get('status') == 'queued':
                        # Delete the job from database
                        self.database.delete_job(job_id)
                        logger.info(f"Cancelled and deleted queued job {job_id}")
                        return True
                    else:
                        # If job exists in any other state, delete it anyway
                        if job:
                            self.database.delete_job(job_id)
                            logger.info(f"Deleted job {job_id} with status {job.get('status')}")
                            return True
                        job_status = job.get('status') if job else 'unknown'
                        raise ValueError(f"Job {job_id} not found or cannot be cancelled (status: {job_status})")
                except Exception as e:
                    logger.error(f"Error cancelling job {job_id}: {e}")
                    raise ValueError(f"Cannot cancel job {job_id}: {str(e)}")
    
    def start(self, daemon: bool = False):
        """Start the scheduler."""
        if self._running:
            logger.warning("Scheduler already running")
            return
        
        self._running = True
        self.gpu_monitor.start()
        
        self._scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=daemon)
        self._scheduler_thread.start()
        
        logger.info("GPU Scheduler started")
    
    def stop(self):
        """Stop the scheduler."""
        if not self._running:
            return
        
        self._running = False
        self.gpu_monitor.stop()
        
        if self._scheduler_thread:
            self._scheduler_thread.join(timeout=5)
        
        # Clean up running jobs
        for job_id in list(self.running_jobs.keys()):
            self.job_manager.kill_job(job_id)
        
        logger.info("GPU Scheduler stopped")
    
    def _scheduler_loop(self):
        """Main scheduling loop."""
        while self._running:
            try:
                self._schedule_iteration()
                time.sleep(1)  # Check every second
            except Exception as e:
                logger.error(f"Error in scheduler loop: {e}", exc_info=True)
    
    def _schedule_iteration(self):
        """Single iteration of scheduling logic."""
        with self._lock:
            # Get current GPU status
            gpu_status = self.gpu_monitor.get_all_gpus()
            
            # Check if we can schedule new jobs
            available_gpus = self._get_available_gpus(gpu_status)
            
            if available_gpus and not self.job_queue.empty():
                # Get next job based on policy
                next_job = self._get_next_job(gpu_status)
                
                if next_job and self._can_schedule(next_job, available_gpus):
                    self._launch_job(next_job, available_gpus)
            
            # Check running jobs for completion
            self._check_running_jobs()
    
    def _get_available_gpus(self, gpu_status: List) -> List[int]:
        """Get list of available GPU IDs.
        
        Args:
            gpu_status: List of GPUInfo objects or dicts
            
        Returns:
            List of available GPU IDs
        """
        available = []
        threshold = self.config['scheduler'].get('utilization_threshold', 0.8)
        
        for gpu in gpu_status:
            # Handle both GPUInfo objects and dicts
            if hasattr(gpu, 'utilization'):
                # GPUInfo object
                utilization = gpu.utilization
                gpu_id = gpu.gpu_id
            else:
                # Dictionary
                utilization = gpu.get('utilization_percent', gpu.get('utilization', 0))
                gpu_id = gpu.get('device_id', gpu.get('gpu_id', 0))
            
            if utilization < threshold * 100:
                available.append(gpu_id)
        
        return available
    
    def _get_next_job(self, gpu_status: List[Dict]) -> Optional[Dict]:
        """Get next job to schedule based on policy."""
        if self.job_queue.empty():
            return None
        
        # Get job from queue (priority queue handles ordering)
        _, job_id, job = self.job_queue.get()
        return job
    
    def _can_schedule(self, job: Dict, available_gpus: List[int]) -> bool:
        """Check if job can be scheduled on available GPUs."""
        return len(available_gpus) >= job['gpu_required']
    
    def _launch_job(self, job: Dict, available_gpus: List[int]):
        """Launch a job on specified GPUs."""
        job_id = job['id']
        gpu_ids = available_gpus[:job['gpu_required']]
        
        # Launch job (using start_job instead of launch_job)
        # Convert dict to Job object for job_manager
        try:
            from scheduler.queue import Job as JobModel
            job_model = JobModel(
                job_id=job_id,
                user=job['user'],
                command=job['command'],
                gpu_count=job['gpu_required'],
                priority=job['priority']
            )
            success = self.job_manager.start_job(job_model, gpu_ids)
        except Exception as e:
            logger.error(f"Failed to launch job {job_id}: {e}")
            success = False
        
        if success:
            job['status'] = 'running'
            job['started_at'] = datetime.now()
            job['gpu_ids'] = gpu_ids
            self.running_jobs[job_id] = job
            try:
                self.database.update_job_status(job_id, 'running')
            except Exception as e:
                logger.warning(f"Failed to update job status in database: {e}")
            logger.info(f"Launched job {job_id} on GPUs {gpu_ids}")
    
    def _check_running_jobs(self):
        """Check status of running jobs."""
        # First, check for completed jobs using job_manager
        completed_jobs = self.job_manager.check_job_completion()
        
        # Debug logging
        if completed_jobs:
            print(f"[SCHEDULER] Found {len(completed_jobs)} completed jobs")
        
        # Process completed jobs
        for job in completed_jobs:
            job_id = job.job_id
            if job_id in self.running_jobs:
                # Update running_jobs dict
                self.running_jobs[job_id]['status'] = job.status
                self.running_jobs[job_id]['end_time'] = job.end_time
                
                # Update database - pass datetime object, not ISO string
                self.database.update_job_status(
                    job_id, 
                    job.status,
                    end_time=job.end_time  # Pass datetime object directly
                )
                
                # Move to completed or log failure
                if job.status == 'completed':
                    self.completed_jobs.append(self.running_jobs[job_id])
                    logger.info(f"Job {job_id} completed successfully")
                else:
                    logger.error(f"Job {job_id} failed")
                
                # Remove from running jobs
                del self.running_jobs[job_id]
    
    def _generate_job_id(self) -> str:
        """Generate unique job ID."""
        import uuid
        return f"job_{uuid.uuid4().hex[:12]}"
    
    def configure_policy(self, policy_type: str, parameters: Optional[Dict] = None):
        """Switch scheduling policy at runtime."""
        from scheduler.policies import get_policy
        
        self.policy = get_policy(policy_type, parameters)
        logger.info(f"Switched to {policy_type} policy")
