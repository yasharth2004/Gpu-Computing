"""Demo data generator for GPU Job Scheduler with realistic ML workloads."""
import random
import time
import sys
from typing import List, Dict, Any
from datetime import datetime, timedelta


class DemoDataGenerator:
    """Generates realistic demo jobs for visualization."""
    
    # Use full Python path to avoid PATH issues in subprocess
    PYTHON_EXE = sys.executable
    
    # Build command as a list of arguments (for subprocess without shell=True)
    _DEMO_SCRIPT = "experiments/quick_demo.py"
    _CMD_LIST = [PYTHON_EXE, _DEMO_SCRIPT]
    _CMD_STR = f"{PYTHON_EXE} {_DEMO_SCRIPT}"
    
    # ML workload templates (DEMO VERSION - Real GPU jobs under 30 seconds)
    WORKLOAD_TEMPLATES = [
        # Deep Learning Training
        {
            'name': 'ResNet50 Training',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 7,
            'estimated_duration': 20,  # 20 seconds
            'category': 'training'
        },
        {
            'name': 'BERT Fine-tuning',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 8,
            'estimated_duration': 25,  # 25 seconds
            'category': 'nlp'
        },
        {
            'name': 'GPT Model Training',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 9,
            'estimated_duration': 30,  # 30 seconds
            'category': 'nlp'
        },
        {
            'name': 'YOLOv8 Object Detection',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 6,
            'estimated_duration': 22,  # 22 seconds
            'category': 'cv'
        },
        {
            'name': 'GAN Training',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 5,
            'estimated_duration': 18,  # 18 seconds
            'category': 'generative'
        },
        # Inference Tasks
        {
            'name': 'Batch Inference',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 4,
            'estimated_duration': 15,  # 15 seconds
            'category': 'inference'
        },
        {
            'name': 'Model Evaluation',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 3,
            'estimated_duration': 20,  # 20 seconds
            'category': 'evaluation'
        },
        # Hyperparameter Tuning
        {
            'name': 'AutoML Search',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 6,
            'estimated_duration': 25,  # 25 seconds
            'category': 'automl'
        },
        {
            'name': 'Grid Search',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 5,
            'estimated_duration': 18,  # 18 seconds
            'category': 'tuning'
        },
        # Data Processing
        {
            'name': 'Data Preprocessing',
            'command': _CMD_STR,
            'gpu_count': 1,
            'priority': 2,
            'estimated_duration': 15,  # 15 seconds
            'category': 'preprocessing'
        },
    ]
    
    USERS = ['alice', 'bob', 'charlie', 'diana', 'eve', 'frank']
    
    @staticmethod
    def generate_job(user: str = None, template: Dict = None) -> Dict[str, Any]:
        """Generate a single demo job.
        
        Args:
            user: User name (random if None)
            template: Workload template (random if None)
            
        Returns:
            Job configuration dict
        """
        if user is None:
            user = random.choice(DemoDataGenerator.USERS)
        
        if template is None:
            template = random.choice(DemoDataGenerator.WORKLOAD_TEMPLATES)
        
        # Use exactly 1 GPU (for single GPU systems like RTX 3050)
        gpu_count = 1  # Always use 1 GPU
        
        priority = template['priority'] + random.randint(-2, 2)
        priority = max(1, min(priority, 10))  # Keep in range 1-10
        
        duration = template['estimated_duration']
        duration = int(duration * random.uniform(0.8, 1.2))  # ±20% variance
        
        return {
            'user': user,
            'command': template['command'],
            'gpu_count': gpu_count,
            'priority': priority,
            'estimated_duration': duration,
            'category': template['category'],
            'name': template['name']
        }
    
    @staticmethod
    def generate_batch(count: int = 10, users: List[str] = None) -> List[Dict[str, Any]]:
        """Generate a batch of demo jobs.
        
        Args:
            count: Number of jobs to generate
            users: List of users (uses default if None)
            
        Returns:
            List of job configurations
        """
        if users is None:
            users = DemoDataGenerator.USERS
        
        jobs = []
        for _ in range(count):
            user = random.choice(users)
            jobs.append(DemoDataGenerator.generate_job(user=user))
        
        return jobs
    
    @staticmethod
    def generate_realistic_workload(duration_minutes: int = 60) -> List[Dict[str, Any]]:
        """Generate a realistic workload over a time period.
        
        Simulates realistic job arrival patterns with peaks and valleys.
        
        Args:
            duration_minutes: Duration of the workload in minutes
            
        Returns:
            List of jobs with arrival times
        """
        jobs = []
        current_time = datetime.now()
        
        # Generate jobs with Poisson-like arrival
        time_intervals = []
        elapsed = 0
        
        while elapsed < duration_minutes * 60:  # Convert to seconds
            # Average 1 job every 5 minutes, but with variance
            interval = random.expovariate(1.0 / 300)  # Lambda = 1/300
            elapsed += interval
            time_intervals.append(interval)
        
        # Create jobs for each arrival time
        arrival_time = current_time
        for interval in time_intervals:
            arrival_time += timedelta(seconds=interval)
            job = DemoDataGenerator.generate_job()
            job['arrival_time'] = arrival_time.isoformat()
            jobs.append(job)
        
        return jobs
    
    @staticmethod
    def generate_comparison_dataset() -> Dict[str, List[Dict[str, Any]]]:
        """Generate dataset for comparing scheduling strategies.
        
        Returns:
            Dict with 'jobs' and comparison scenarios
        """
        # Create a fixed set of diverse jobs
        jobs = []
        
        # High priority urgent jobs
        for i in range(3):
            jobs.append({
                'user': 'alice',
                'command': f'python urgent_task_{i}.py',
                'gpu_count': 1,
                'priority': 9,
                'estimated_duration': 20,  # 20 seconds
                'category': 'urgent'
            })
        
        # Large training jobs
        for i in range(2):
            jobs.append({
                'user': 'bob',
                'command': f'python large_training_{i}.py',
                'gpu_count': 4,
                'priority': 7,
                'estimated_duration': 50,  # 50 seconds
                'category': 'training'
            })
        
        # Medium inference jobs
        for i in range(5):
            jobs.append({
                'user': 'charlie',
                'command': f'python inference_{i}.py',
                'gpu_count': 2,
                'priority': 5,
                'estimated_duration': 30,  # 30 seconds
                'category': 'inference'
            })
        
        # Low priority batch jobs
        for i in range(4):
            jobs.append({
                'user': 'diana',
                'command': f'python batch_job_{i}.py',
                'gpu_count': 1,
                'priority': 3,
                'estimated_duration': 40,  # 40 seconds
                'category': 'batch'
            })
        
        return {
            'jobs': jobs,
            'total_count': len(jobs),
            'total_gpu_hours': sum(j['gpu_count'] * j['estimated_duration'] / 3600 for j in jobs),
            'priority_distribution': {
                'high': len([j for j in jobs if j['priority'] >= 7]),
                'medium': len([j for j in jobs if 4 <= j['priority'] < 7]),
                'low': len([j for j in jobs if j['priority'] < 4]),
            }
        }
    
    @staticmethod
    def generate_cpu_simulation_dataset() -> List[Dict[str, Any]]:
        """Generate jobs optimized for CPU-only comparison.
        
        Returns:
            List of CPU-compatible jobs
        """
        cpu_jobs = []
        
        templates = [
            {'name': 'CPU Training (Small)', 'duration': 40, 'priority': 5},
            {'name': 'CPU Inference', 'duration': 20, 'priority': 4},
            {'name': 'Data Processing', 'duration': 30, 'priority': 3},
            {'name': 'Model Evaluation', 'duration': 25, 'priority': 6},
        ]
        
        for i in range(10):
            template = random.choice(templates)
            cpu_jobs.append({
                'user': random.choice(DemoDataGenerator.USERS),
                'command': f"python cpu_{template['name'].lower().replace(' ', '_')}_{i}.py",
                'gpu_count': 0,  # CPU only
                'priority': template['priority'] + random.randint(-1, 1),
                'estimated_duration': int(template['duration'] * random.uniform(0.8, 1.2)),
                'category': 'cpu',
                'name': f"{template['name']} #{i+1}"
            })
        
        return cpu_jobs
