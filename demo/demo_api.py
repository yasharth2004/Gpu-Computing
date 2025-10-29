"""Demo API endpoints for visualization and automated demonstrations."""
from flask import Blueprint, jsonify, request
import threading
import time
import random
from typing import List, Dict, Any

from demo.demo_data import DemoDataGenerator
from scheduler.core import GPUScheduler
from scheduler.policies import FIFOPolicy, PriorityPolicy, AdaptivePolicy, FairnessPolicy
from storage.database import Database

demo_bp = Blueprint('demo', __name__, url_prefix='/api/demo')

# Global state
auto_mode_active = False
auto_mode_thread = None
demo_scheduler = None


def get_scheduler():
    """Get scheduler instance from app context."""
    from flask import current_app
    return current_app.config.get('scheduler')


def get_database():
    """Get database instance from app context."""
    from flask import current_app
    return current_app.config.get('database')


@demo_bp.route('/generate-jobs', methods=['POST'])
def generate_jobs():
    """Generate demo jobs.
    
    Body:
        count: Number of jobs to generate (default: 10)
        auto_submit: Whether to auto-submit jobs (default: false)
    """
    data = request.get_json() or {}
    count = data.get('count', 10)
    auto_submit = data.get('auto_submit', False)
    
    jobs = DemoDataGenerator.generate_batch(count=count)
    
    if auto_submit:
        scheduler = get_scheduler()
        submitted_jobs = []
        
        for job in jobs:
            try:
                # Format job spec correctly for scheduler
                job_spec = {
                    'name': job.get('name', f"Job-{random.randint(1000, 9999)}"),
                    'user': job['user'],
                    'command': job['command'],
                    'gpu_required': job.get('gpu_count', 1),  # Note: scheduler uses 'gpu_required'
                    'priority': job.get('priority', 5),
                    'memory_gb': job.get('memory_gb', 8),
                    'checkpoint_enabled': job.get('checkpoint_enabled', False),
                    'max_runtime_hours': job.get('estimated_duration', 3600) / 3600.0
                }
                job_id = scheduler.submit_job(job_spec)
                submitted_jobs.append(job_id)
            except Exception as e:
                print(f"Error submitting job: {e}")
        
        return jsonify({
            'generated': len(jobs),
            'submitted': len(submitted_jobs),
            'job_ids': submitted_jobs
        })
    
    return jsonify({
        'generated': len(jobs),
        'jobs': jobs
    })


@demo_bp.route('/auto-mode', methods=['POST'])
def toggle_auto_mode():
    """Toggle auto-submission mode.
    
    Body:
        enabled: Boolean to enable/disable
        interval: Seconds between job submissions (default: 30)
        job_count: Jobs to submit each interval (default: 1-3)
    """
    global auto_mode_active, auto_mode_thread
    
    data = request.get_json() or {}
    enabled = data.get('enabled', False)
    interval = data.get('interval', 30)
    job_count_range = data.get('job_count', [1, 3])
    
    if enabled and not auto_mode_active:
        auto_mode_active = True
        auto_mode_thread = threading.Thread(
            target=auto_submit_jobs,
            args=(interval, job_count_range),
            daemon=True
        )
        auto_mode_thread.start()
        return jsonify({'status': 'started', 'interval': interval})
    
    elif not enabled and auto_mode_active:
        auto_mode_active = False
        return jsonify({'status': 'stopped'})
    
    return jsonify({'status': 'no_change', 'active': auto_mode_active})


def auto_submit_jobs(interval: int, job_count_range: List[int]):
    """Background thread to auto-submit jobs."""
    global auto_mode_active
    
    # Import inside thread to avoid context issues
    from flask import current_app
    from scheduler.core import GPUScheduler
    
    # Get app instance
    from web_dashboard.app import app, scheduler as global_scheduler
    
    with app.app_context():
        while auto_mode_active:
            try:
                # Generate and submit random number of jobs
                count = random.randint(job_count_range[0], job_count_range[1])
                jobs = DemoDataGenerator.generate_batch(count=count)
                
                for job in jobs:
                    if not auto_mode_active:
                        break
                    
                    try:
                        # Format job spec correctly for scheduler
                        job_spec = {
                            'name': job.get('name', f"Job-{random.randint(1000, 9999)}"),
                            'user': job['user'],
                            'command': job['command'],
                            'gpu_required': job.get('gpu_count', 1),  # Note: scheduler uses 'gpu_required'
                            'priority': job.get('priority', 5),
                            'memory_gb': job.get('memory_gb', 8),
                            'checkpoint_enabled': job.get('checkpoint_enabled', False),
                            'max_runtime_hours': job.get('estimated_duration', 3600) / 3600.0
                        }
                        global_scheduler.submit_job(job_spec)
                    except Exception as e:
                        print(f"Auto-submit error: {e}")
                
                # Wait for next interval
                time.sleep(interval)
            
            except Exception as e:
                print(f"Auto-mode error: {e}")
                auto_mode_active = False


@demo_bp.route('/recommend-policy', methods=['POST'])
def recommend_policy():
    """Recommend best scheduling policy based on workload.
    
    Body:
        jobs: List of job configurations (optional, will analyze current queue if not provided)
    """
    data = request.get_json() or {}
    jobs = data.get('jobs')
    
    if not jobs:
        # Analyze current queue
        database = get_database()
        jobs_data = database.get_jobs(status='queued', limit=100)
        jobs = jobs_data
    
    if not jobs:
        return jsonify({
            'recommendation': 'fifo',
            'reason': 'No jobs to analyze, using default FIFO policy',
            'confidence': 0.5
        })
    
    # Analyze workload characteristics
    analysis = analyze_workload(jobs)
    
    # Recommend policy based on analysis
    if analysis['priority_variance'] > 2.5:
        policy = 'priority'
        reason = f"High priority variance ({analysis['priority_variance']:.1f}) - Priority policy will ensure high-priority jobs run first"
        confidence = 0.9
    
    elif analysis['user_count'] > 5 and analysis['user_fairness'] < 0.7:
        policy = 'fairness'
        reason = f"Multiple users ({analysis['user_count']}) with uneven distribution - Fairness policy will balance resources"
        confidence = 0.85
    
    elif analysis['size_variance'] > 2.0 and analysis['long_jobs_ratio'] > 0.3:
        policy = 'adaptive'
        reason = f"Mixed job sizes and {analysis['long_jobs_ratio']*100:.0f}% long jobs - Adaptive policy will optimize utilization"
        confidence = 0.8
    
    else:
        policy = 'fifo'
        reason = "Workload is relatively uniform - FIFO provides simplicity and fairness"
        confidence = 0.7
    
    return jsonify({
        'recommendation': policy,
        'reason': reason,
        'confidence': confidence,
        'analysis': analysis,
        'alternatives': get_policy_alternatives(policy, analysis)
    })


def analyze_workload(jobs: List[Dict]) -> Dict[str, Any]:
    """Analyze workload characteristics."""
    if not jobs:
        return {}
    
    priorities = [j.get('priority', 5) for j in jobs]
    durations = [j.get('estimated_duration', 3600) for j in jobs]
    gpu_counts = [j.get('gpu_count', 1) for j in jobs]
    users = [j.get('user', 'unknown') for j in jobs]
    
    # Calculate statistics
    import statistics
    
    priority_mean = statistics.mean(priorities) if priorities else 5
    priority_variance = statistics.variance(priorities) if len(priorities) > 1 else 0
    
    duration_mean = statistics.mean(durations) if durations else 3600
    duration_variance = statistics.variance(durations) if len(durations) > 1 else 0
    
    # Normalize variance (coefficient of variation)
    size_variance = (statistics.stdev(durations) / duration_mean) if duration_mean > 0 else 0
    
    # Long jobs ratio (> 1 hour)
    long_jobs = sum(1 for d in durations if d > 3600)
    long_jobs_ratio = long_jobs / len(durations) if durations else 0
    
    # User fairness (entropy-based)
    user_counts = {}
    for user in users:
        user_counts[user] = user_counts.get(user, 0) + 1
    
    total = len(users)
    user_fairness = 1.0
    if len(user_counts) > 1:
        # Simple fairness: 1 - (std_dev / mean)
        counts = list(user_counts.values())
        user_fairness = 1 - (statistics.stdev(counts) / statistics.mean(counts))
    
    return {
        'job_count': len(jobs),
        'user_count': len(user_counts),
        'priority_mean': round(priority_mean, 2),
        'priority_variance': round(priority_variance, 2),
        'duration_mean': round(duration_mean, 0),
        'size_variance': round(size_variance, 2),
        'long_jobs_ratio': round(long_jobs_ratio, 2),
        'user_fairness': round(user_fairness, 2),
        'avg_gpu_count': round(sum(gpu_counts) / len(gpu_counts), 1) if gpu_counts else 1
    }


def get_policy_alternatives(recommended: str, analysis: Dict) -> List[Dict[str, str]]:
    """Get alternative policy recommendations."""
    policies = {
        'fifo': {
            'name': 'FIFO',
            'description': 'First-In-First-Out - Simple and fair ordering',
            'best_for': 'Uniform workloads, equal priorities'
        },
        'priority': {
            'name': 'Priority',
            'description': 'High-priority jobs first',
            'best_for': 'Urgent tasks, SLA requirements'
        },
        'adaptive': {
            'name': 'Adaptive',
            'description': 'Dynamic scheduling based on system state',
            'best_for': 'Mixed workloads, optimizing throughput'
        },
        'fairness': {
            'name': 'Fairness',
            'description': 'Balance resources across users',
            'best_for': 'Multi-user environments, preventing starvation'
        }
    }
    
    alternatives = []
    for policy_name, info in policies.items():
        if policy_name != recommended:
            alternatives.append({
                'policy': policy_name,
                'name': info['name'],
                'description': info['description'],
                'best_for': info['best_for']
            })
    
    return alternatives


@demo_bp.route('/comparison-data', methods=['GET'])
def get_comparison_data():
    """Get dataset for comparing scheduling strategies."""
    dataset = DemoDataGenerator.generate_comparison_dataset()
    return jsonify(dataset)


@demo_bp.route('/simulate-comparison', methods=['POST'])
def simulate_comparison():
    """Simulate and compare different scheduling policies.
    
    This creates a theoretical comparison without actually running jobs.
    """
    data = request.get_json() or {}
    jobs = data.get('jobs')
    
    if not jobs:
        dataset = DemoDataGenerator.generate_comparison_dataset()
        jobs = dataset['jobs']
    
    # Simulate each policy
    results = {}
    
    for policy_name in ['fifo', 'priority', 'adaptive']:
        metrics = simulate_policy(policy_name, jobs)
        results[policy_name] = metrics
    
    # Add comparison metrics
    results['comparison'] = {
        'winner_throughput': max(results.items(), key=lambda x: x[1]['throughput'])[0],
        'winner_wait_time': min(results.items(), key=lambda x: x[1]['avg_wait_time'])[0],
        'winner_fairness': max(results.items(), key=lambda x: x[1]['fairness_index'])[0],
    }
    
    return jsonify(results)


def simulate_policy(policy_name: str, jobs: List[Dict]) -> Dict[str, Any]:
    """Simulate job execution with a specific policy."""
    import copy
    
    # Sort jobs based on policy
    sorted_jobs = copy.deepcopy(jobs)
    
    if policy_name == 'fifo':
        pass  # Keep original order
    elif policy_name == 'priority':
        sorted_jobs.sort(key=lambda j: j.get('priority', 5), reverse=True)
    elif policy_name == 'adaptive':
        # Simple adaptive: balance priority and duration
        sorted_jobs.sort(key=lambda j: (j.get('priority', 5) * 10 / j.get('estimated_duration', 3600)), reverse=True)
    
    # Simulate execution (assuming 8 GPUs available)
    total_gpus = 8
    current_time = 0
    completed_jobs = []
    active_jobs = []
    queue = sorted_jobs.copy()
    
    job_wait_times = []
    job_turnaround_times = []
    
    while queue or active_jobs:
        # Try to start new jobs
        started_any = True
        while started_any and queue:
            started_any = False
            available_gpus = total_gpus - sum(j['gpu_count'] for j in active_jobs)
            
            for job in queue:
                if job['gpu_count'] <= available_gpus:
                    job['start_time'] = current_time
                    job['wait_time'] = current_time  # Simplified
                    job_wait_times.append(job['wait_time'])
                    active_jobs.append(job)
                    queue.remove(job)
                    available_gpus -= job['gpu_count']
                    started_any = True
                    break
        
        # Find next completion time
        if active_jobs:
            next_completion = min(
                j['start_time'] + j['estimated_duration'] 
                for j in active_jobs
            )
            current_time = next_completion
            
            # Complete jobs
            completed_now = [
                j for j in active_jobs 
                if j['start_time'] + j['estimated_duration'] <= current_time
            ]
            
            for job in completed_now:
                job['completion_time'] = current_time
                job['turnaround_time'] = current_time  # Simplified
                job_turnaround_times.append(job['turnaround_time'])
                completed_jobs.append(job)
                active_jobs.remove(job)
        else:
            break
    
    # Calculate metrics
    total_time = current_time
    throughput = len(completed_jobs) / (total_time / 3600) if total_time > 0 else 0
    avg_wait_time = sum(job_wait_times) / len(job_wait_times) if job_wait_times else 0
    avg_turnaround = sum(job_turnaround_times) / len(job_turnaround_times) if job_turnaround_times else 0
    
    # Simple fairness index (coefficient of variation of wait times)
    import statistics
    fairness_index = 1 - (statistics.stdev(job_wait_times) / statistics.mean(job_wait_times)) if len(job_wait_times) > 1 and statistics.mean(job_wait_times) > 0 else 1.0
    fairness_index = max(0, min(1, fairness_index))
    
    return {
        'total_time': round(total_time, 0),
        'completed_jobs': len(completed_jobs),
        'throughput': round(throughput, 2),
        'avg_wait_time': round(avg_wait_time, 0),
        'avg_turnaround_time': round(avg_turnaround, 0),
        'fairness_index': round(fairness_index, 2)
    }
