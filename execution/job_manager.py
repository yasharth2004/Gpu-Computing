"""Job manager coordinating execution."""
from typing import Optional, Dict, Any, List
from datetime import datetime
from scheduler.queue import Job
from execution.process_manager import ProcessManager
from execution.checkpoint_handler import CheckpointHandler


class JobManager:
    """Manage job execution lifecycle."""
    
    def __init__(self, checkpoint_dir: str = "checkpoints"):
        """Initialize job manager.
        
        Args:
            checkpoint_dir: Directory for checkpoints
        """
        self.process_manager = ProcessManager()
        self.checkpoint_handler = CheckpointHandler(checkpoint_dir)
        self._running_jobs: Dict[str, Job] = {}  # job_id -> Job
    
    def start_job(self, job: Job, gpu_ids: List[int]) -> bool:
        """Start a job.
        
        Args:
            job: Job to start
            gpu_ids: GPU IDs to assign
            
        Returns:
            True if started successfully
        """
        try:
            print(f"🚀 Starting job {job.job_id}: {job.command}")
            print(f"   GPU IDs: {gpu_ids}")
            
            # Check if job has checkpoint
            checkpoint_path = None
            if self.checkpoint_handler.has_checkpoint(job.job_id):
                checkpoint_path = self.checkpoint_handler.create_checkpoint_path(job.job_id)
                print(f"Resuming job {job.job_id} from checkpoint")
            
            # Prepare environment variables
            env_vars = {
                'JOB_ID': job.job_id,
                'JOB_USER': job.user,
                'GPU_COUNT': str(len(gpu_ids)),
            }
            
            if checkpoint_path:
                env_vars['CHECKPOINT_PATH'] = checkpoint_path
            
            # Launch process
            print(f"   Launching process...")
            handle = self.process_manager.launch_process(
                command=job.command,
                gpu_ids=gpu_ids,
                env_vars=env_vars,
            )
            
            # Update job
            job.process_id = handle.pid
            job.gpu_ids = gpu_ids
            job.start_time = datetime.now()
            job.status = "running"
            
            self._running_jobs[job.job_id] = job
            
            print(f"✅ Job {job.job_id} started successfully (PID={handle.pid})")
            return True
            
        except Exception as e:
            print(f"❌ Error starting job {job.job_id}: {e}")
            import traceback
            traceback.print_exc()
            job.status = "failed"
            return False
    
    def pause_job(self, job_id: str) -> bool:
        """Pause a running job.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if paused successfully
        """
        if job_id not in self._running_jobs:
            return False
        
        job = self._running_jobs[job_id]
        
        if job.process_id is None:
            return False
        
        # Pause process
        if self.process_manager.pause_process(job.process_id):
            job.status = "paused"
            
            # Save checkpoint metadata
            self.checkpoint_handler.save_checkpoint_metadata(
                job_id=job_id,
                metadata={
                    'job_id': job_id,
                    'user': job.user,
                    'command': job.command,
                    'gpu_ids': job.gpu_ids,
                    'start_time': job.start_time.isoformat() if job.start_time else None,
                    'pause_time': datetime.now().isoformat(),
                }
            )
            
            return True
        
        return False
    
    def resume_job(self, job_id: str) -> bool:
        """Resume a paused job.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if resumed successfully
        """
        if job_id not in self._running_jobs:
            return False
        
        job = self._running_jobs[job_id]
        
        if job.process_id is None:
            return False
        
        # Resume process
        if self.process_manager.resume_process(job.process_id):
            job.status = "running"
            return True
        
        return False
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if cancelled successfully
        """
        if job_id not in self._running_jobs:
            return False
        
        job = self._running_jobs[job_id]
        
        if job.process_id is None:
            return False
        
        # Terminate process
        if self.process_manager.terminate_process(job.process_id):
            job.status = "cancelled"
            job.end_time = datetime.now()
            del self._running_jobs[job_id]
            return True
        
        return False
    
    def check_job_completion(self) -> List[Job]:
        """Check for completed jobs.
        
        Returns:
            List of completed jobs
        """
        completed_jobs = []
        jobs_to_remove = []
        
        print(f"[JOB_MANAGER] Checking {len(self._running_jobs)} running jobs for completion")
        
        for job_id, job in self._running_jobs.items():
            if job.process_id is None:
                continue
            
            is_running = self.process_manager.is_process_running(job.process_id)
            print(f"[JOB_MANAGER]   Job {job_id} (PID {job.process_id}): is_running={is_running}")
            
            if not is_running:
                # Job has finished
                handle = self.process_manager.get_process_handle(job.process_id)
                
                # Ensure returncode is updated by calling poll() again
                if handle:
                    handle.process.poll()
                    print(f"🔍 Job {job_id} finished, PID={job.process_id}, returncode={handle.process.returncode}")
                else:
                    print(f"⚠️  Job {job_id} finished but handle is None")
                
                if handle and handle.process.returncode == 0:
                    job.status = "completed"
                    print(f"✅ Job {job_id} completed successfully (returncode=0)")
                else:
                    job.status = "failed"
                    returncode = handle.process.returncode if handle else "unknown"
                    # Get stderr output from process manager logs if available
                    stderr_output = ""
                    try:
                        out_err = self.process_manager.get_process_output(job.process_id)
                        if out_err and out_err.get('stderr'):
                            stderr_output = out_err.get('stderr')
                    except Exception:
                        stderr_output = ""

                    print(f"❌ Job {job_id} failed (returncode={returncode})")
                    if stderr_output:
                        print(f"   Error output: {stderr_output[:500]}")  # First 500 chars
                
                job.end_time = datetime.now()
                completed_jobs.append(job)
                jobs_to_remove.append(job_id)
                
                # Clean up process handle now that we've checked it
                if handle and job.process_id:
                    self.process_manager.cleanup_process(job.process_id)
        
        # Remove completed jobs from running list
        for job_id in jobs_to_remove:
            del self._running_jobs[job_id]
        
        return completed_jobs
    
    def get_running_jobs(self) -> List[Job]:
        """Get all running jobs.
        
        Returns:
            List of running jobs
        """
        return list(self._running_jobs.values())
    
    def get_job_status(self, job_id: str) -> Optional[str]:
        """Get job status.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job status or None
        """
        if job_id in self._running_jobs:
            return self._running_jobs[job_id].status
        return None
    
    def cleanup(self) -> None:
        """Cleanup all running jobs."""
        for job_id in list(self._running_jobs.keys()):
            self.cancel_job(job_id)
        
        self.process_manager.cleanup_finished_processes()
