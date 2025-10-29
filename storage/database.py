"""Database management using SQLAlchemy."""
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
import os
from storage.models import Base, JobModel, MetricModel, UserModel
from scheduler.queue import Job


class Database:
    """Database manager."""
    
    def __init__(self, db_path: str = "scheduler.db"):
        """Initialize database.
        
        Args:
            db_path: Path to SQLite database
        """
        # Expand user path and create parent directory
        db_path = os.path.expanduser(db_path)
        db_dir = os.path.dirname(db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)
        
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False, connect_args={'check_same_thread': False})
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=True, autocommit=False)
        
        # Create tables
        Base.metadata.create_all(self.engine)
    
    def get_session(self) -> Session:
        """Get database session.
        
        Returns:
            Database session
        """
        return self.SessionLocal()
    
    # Job operations
    
    def save_job(self, job: Job) -> None:
        """Save job to database.
        
        Args:
            job: Job to save
        """
        session = self.get_session()
        try:
            job_model = session.query(JobModel).filter_by(job_id=job.job_id).first()
            
            if job_model:
                # Update existing job
                job_model.status = job.status
                job_model.start_time = job.start_time
                job_model.end_time = job.end_time
                job_model.process_id = job.process_id
                job_model.gpu_ids = job.gpu_ids
                job_model.checkpoint_path = job.checkpoint_path
                job_model.job_metadata = job.metadata
            else:
                # Create new job
                job_model = JobModel(
                    job_id=job.job_id,
                    user=job.user,
                    command=job.command,
                    gpu_count=job.gpu_count,
                    priority=job.priority,
                    status=job.status,
                    submit_time=job.submit_time,
                    start_time=job.start_time,
                    end_time=job.end_time,
                    estimated_duration=job.estimated_duration,
                    checkpoint_path=job.checkpoint_path,
                    process_id=job.process_id,
                    gpu_ids=job.gpu_ids,
                    job_metadata=job.metadata,
                )
                session.add(job_model)
            
            session.flush()  # Flush before commit
            session.commit()  # EXPLICITLY COMMIT
            print(f"[DB] ✓ Job {job.job_id} committed to database")
            
            # Verify the job was saved
            test_query = session.query(JobModel).filter_by(job_id=job.job_id).first()
            if test_query:
                print(f"[DB] ✓ Verification: Job {job.job_id} found in database after commit")
            else:
                print(f"[DB] ✗ WARNING: Job {job.job_id} NOT found after commit!")
        except Exception as e:
            session.rollback()
            print(f"[DB] ✗ Failed to commit job {job.job_id}: {e}")
            raise
        finally:
            session.close()
    
    def load_job(self, job_id: str) -> Optional[Job]:
        """Load job from database.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job or None
        """
        with self.get_session() as session:
            job_model = session.query(JobModel).filter_by(job_id=job_id).first()
            
            if not job_model:
                return None
            
            return Job(
                job_id=job_model.job_id,
                user=job_model.user,
                command=job_model.command,
                gpu_count=job_model.gpu_count,
                priority=job_model.priority,
                status=job_model.status,
                submit_time=job_model.submit_time,
                start_time=job_model.start_time,
                end_time=job_model.end_time,
                estimated_duration=job_model.estimated_duration,
                checkpoint_path=job_model.checkpoint_path,
                process_id=job_model.process_id,
                gpu_ids=job_model.gpu_ids or [],
                metadata=job_model.job_metadata or {},
            )
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get a single job by ID.
        
        Args:
            job_id: Job ID
            
        Returns:
            Job dictionary or None if not found
        """
        session = self.get_session()
        try:
            job_model = session.query(JobModel).filter_by(job_id=job_id).first()
            return job_model.to_dict() if job_model else None
        finally:
            session.close()
    
    def get_jobs(
        self,
        user: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get jobs from database.
        
        Args:
            user: Filter by user
            status: Filter by status
            limit: Maximum number of results
            
        Returns:
            List of job dictionaries
        """
        session = self.get_session()
        try:
            query = session.query(JobModel)
            
            if user:
                query = query.filter_by(user=user)
            
            if status:
                query = query.filter_by(status=status)
            
            query = query.order_by(JobModel.submit_time.desc()).limit(limit)
            
            return [job.to_dict() for job in query.all()]
        finally:
            session.close()
    
    def delete_job(self, job_id: str) -> bool:
        """Delete job from database.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if deleted
        """
        with self.get_session() as session:
            job_model = session.query(JobModel).filter_by(job_id=job_id).first()
            
            if job_model:
                session.delete(job_model)
                session.commit()
                return True
            
            return False
    
    def update_job_status(self, job_id: str, status: str, **kwargs) -> bool:
        """Update job status and other fields.
        
        Args:
            job_id: Job ID
            status: New status
            **kwargs: Additional fields to update (start_time, end_time, etc.)
            
        Returns:
            True if updated
        """
        session = self.get_session()
        try:
            job_model = session.query(JobModel).filter_by(job_id=job_id).first()
            
            if job_model:
                job_model.status = status
                
                # Update additional fields
                for key, value in kwargs.items():
                    if hasattr(job_model, key):
                        setattr(job_model, key, value)
                
                # Auto-set timestamps
                from datetime import datetime
                if status == 'running' and not job_model.start_time:
                    job_model.start_time = datetime.now()
                elif status in ['completed', 'failed', 'cancelled'] and not job_model.end_time:
                    job_model.end_time = datetime.now()
                
                session.commit()
                return True
            
            return False
        finally:
            session.close()
    
    # User operations
    
    def get_or_create_user(self, username: str) -> UserModel:
        """Get or create user.
        
        Args:
            username: Username
            
        Returns:
            User model
        """
        with self.get_session() as session:
            user = session.query(UserModel).filter_by(username=username).first()
            
            if not user:
                user = UserModel(username=username)
                session.add(user)
                session.commit()
                session.refresh(user)
            
            return user
    
    def update_user_stats(self, username: str, gpu_hours: float, job_count: int = 1) -> None:
        """Update user statistics.
        
        Args:
            username: Username
            gpu_hours: GPU hours to add
            job_count: Number of jobs to add
        """
        with self.get_session() as session:
            user = session.query(UserModel).filter_by(username=username).first()
            
            if user:
                user.total_gpu_hours += gpu_hours
                user.job_count += job_count
                session.commit()
    
    # Metric operations
    
    def save_metric(
        self,
        metric_type: str,
        metric_name: str,
        value: float,
        job_id: Optional[str] = None,
        gpu_id: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Save metric to database.
        
        Args:
            metric_type: Metric type
            metric_name: Metric name
            value: Metric value
            job_id: Job ID
            gpu_id: GPU ID
            metadata: Additional metadata
        """
        with self.get_session() as session:
            metric = MetricModel(
                timestamp=datetime.now(),
                metric_type=metric_type,
                metric_name=metric_name,
                value=value,
                job_id=job_id,
                gpu_id=gpu_id,
                metadata=metadata,
            )
            session.add(metric)
            session.commit()
    
    def get_metrics(
        self,
        metric_type: Optional[str] = None,
        metric_name: Optional[str] = None,
        job_id: Optional[str] = None,
        gpu_id: Optional[int] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Get metrics from database.
        
        Args:
            metric_type: Filter by metric type
            metric_name: Filter by metric name
            job_id: Filter by job ID
            gpu_id: Filter by GPU ID
            start_time: Start time
            end_time: End time
            limit: Maximum number of results
            
        Returns:
            List of metric dictionaries
        """
        with self.get_session() as session:
            query = session.query(MetricModel)
            
            if metric_type:
                query = query.filter_by(metric_type=metric_type)
            
            if metric_name:
                query = query.filter_by(metric_name=metric_name)
            
            if job_id:
                query = query.filter_by(job_id=job_id)
            
            if gpu_id is not None:
                query = query.filter(MetricModel.gpu_id == gpu_id)
            
            if start_time:
                query = query.filter(MetricModel.timestamp >= start_time)
            
            if end_time:
                query = query.filter(MetricModel.timestamp <= end_time)
            
            query = query.order_by(MetricModel.timestamp.desc()).limit(limit)
            
            return [metric.to_dict() for metric in query.all()]
    
    # Statistics operations
    
    def get_job_statistics(self) -> Dict[str, Any]:
        """Get job statistics.
        
        Returns:
            Statistics dictionary
        """
        session = self.get_session()
        try:
            total_jobs = session.query(func.count(JobModel.id)).scalar()
            
            status_counts = {}
            for status, count in session.query(
                JobModel.status, func.count(JobModel.id)
            ).group_by(JobModel.status).all():
                status_counts[status] = count
            
            user_counts = {}
            for user, count in session.query(
                JobModel.user, func.count(JobModel.id)
            ).group_by(JobModel.user).all():
                user_counts[user] = count
            
            return {
                'total_jobs': total_jobs,
                'status_counts': status_counts,
                'user_counts': user_counts,
            }
        finally:
            session.close()
    
    def cleanup_old_data(self, retention_days: int = 30) -> Dict[str, int]:
        """Clean up old data.
        
        Args:
            retention_days: Days to retain data
            
        Returns:
            Dictionary with cleanup counts
        """
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        with self.get_session() as session:
            # Delete old completed/failed jobs
            deleted_jobs = session.query(JobModel).filter(
                JobModel.end_time < cutoff_date,
                JobModel.status.in_(['completed', 'failed', 'cancelled'])
            ).delete()
            
            # Delete old metrics
            deleted_metrics = session.query(MetricModel).filter(
                MetricModel.timestamp < cutoff_date
            ).delete()
            
            session.commit()
            
            return {
                'deleted_jobs': deleted_jobs,
                'deleted_metrics': deleted_metrics,
            }
