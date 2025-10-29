"""
GPU Job Scheduler
=================

A lightweight, user-space GPU job scheduler for machine learning workloads.

Author: Your Name
Version: 1.0.0
License: MIT
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from scheduler.core import GPUScheduler
from scheduler.queue import JobQueue
from scheduler.policies import FIFOPolicy, PriorityPolicy, AdaptivePolicy

__all__ = [
    "GPUScheduler",
    "JobQueue",
    "FIFOPolicy",
    "PriorityPolicy",
    "AdaptivePolicy",
]
