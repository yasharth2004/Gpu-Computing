"""Job models - Backwards compatibility module.

This module provides backwards compatibility by re-exporting
Job and related classes from scheduler.queue where they are defined.
"""

from scheduler.queue import Job, JobQueue

# Job status constants
class JobStatus:
    """Job status constants."""
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

# Export all
__all__ = ['Job', 'JobQueue', 'JobStatus']
