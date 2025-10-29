"""Database models using SQLAlchemy."""
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class JobModel(Base):
    """Job database model."""
    
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    job_id = Column(String(64), unique=True, nullable=False, index=True)
    user = Column(String(64), nullable=False, index=True)
    command = Column(Text, nullable=False)
    gpu_count = Column(Integer, default=1)
    priority = Column(Integer, default=5)
    status = Column(String(32), default='queued', index=True)
    
    submit_time = Column(DateTime, default=datetime.now, nullable=False)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    
    estimated_duration = Column(Integer, nullable=True)  # seconds
    checkpoint_path = Column(String(512), nullable=True)
    process_id = Column(Integer, nullable=True)
    gpu_ids = Column(JSON, nullable=True)
    job_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    # Relationships
    metrics = relationship('MetricModel', back_populates='job', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'job_id': self.job_id,
            'user': self.user,
            'command': self.command,
            'gpu_count': self.gpu_count,
            'priority': self.priority,
            'status': self.status,
            'submit_time': self.submit_time.isoformat() if self.submit_time else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'estimated_duration': self.estimated_duration,
            'checkpoint_path': self.checkpoint_path,
            'process_id': self.process_id,
            'gpu_ids': self.gpu_ids,
            'metadata': self.job_metadata,  # Map back to 'metadata' key for API compatibility
        }


class MetricModel(Base):
    """Metric database model."""
    
    __tablename__ = 'metrics'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.now, nullable=False, index=True)
    metric_type = Column(String(32), nullable=False, index=True)
    metric_name = Column(String(64), nullable=False, index=True)
    value = Column(Float, nullable=False)
    
    job_id = Column(String(64), ForeignKey('jobs.job_id'), nullable=True, index=True)
    gpu_id = Column(Integer, nullable=True, index=True)
    metric_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    # Relationships
    job = relationship('JobModel', back_populates='metrics')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'metric_type': self.metric_type,
            'metric_name': self.metric_name,
            'value': self.value,
            'job_id': self.job_id,
            'gpu_id': self.gpu_id,
            'metadata': self.metric_metadata,  # Map back to 'metadata' key for API compatibility
        }


class UserModel(Base):
    """User database model."""
    
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    email = Column(String(128), nullable=True)
    max_gpu_hours = Column(Float, nullable=True)  # Maximum GPU hours allocation
    total_gpu_hours = Column(Float, default=0.0)  # Total GPU hours used
    job_count = Column(Integer, default=0)  # Total jobs submitted
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    user_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'max_gpu_hours': self.max_gpu_hours,
            'total_gpu_hours': self.total_gpu_hours,
            'job_count': self.job_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'metadata': self.user_metadata,  # Map back to 'metadata' key for API compatibility
        }
