"""Flask web dashboard for GPU Job Scheduler."""
from flask import Flask, render_template, jsonify, request
from typing import Dict, Any
import threading
import time

# Import scheduler components
from scheduler.core import GPUScheduler
from scheduler.config import config
from scheduler.policies import FIFOPolicy, PriorityPolicy, AdaptivePolicy, FairnessPolicy
from monitoring.gpu_monitor import GPUMonitor
from storage.database import Database

# Import demo API
from demo.demo_api import demo_bp

app = Flask(__name__)
app.config['SECRET_KEY'] = config.get('web', 'secret_key', 'change-this-in-production')

# Register demo blueprint
app.register_blueprint(demo_bp)

# Global scheduler instance
scheduler: GPUScheduler = None
gpu_monitor: GPUMonitor = None
database: Database = None


def init_scheduler():
    """Initialize scheduler components."""
    global scheduler, gpu_monitor, database
    
    # Initialize components
    gpu_monitor = GPUMonitor(monitor_interval=config.get('gpu', 'monitor_interval', 1.0))
    database = Database(config.get('storage', 'database_path', 'scheduler.db'))
    
    # Get policy name and create policy instance
    policy_name = config.get('scheduler', 'default_policy', 'fifo')
    policy_map = {
        'fifo': FIFOPolicy(),
        'priority': PriorityPolicy(),
        'adaptive': AdaptivePolicy(),
        'fairness': FairnessPolicy()
    }
    policy = policy_map.get(policy_name.lower(), FIFOPolicy())
    
    # Create scheduler config that uses the same database
    scheduler_config = {
        'scheduler': {
            'default_policy': policy_name,
            'max_queue_size': 1000,
            'job_timeout_hours': 24,
            'checkpoint_interval_minutes': 15
        },
        'monitoring': {
            'gpu_poll_interval_seconds': config.get('gpu', 'monitor_interval', 1.0),
            'metrics_retention_days': 30,
            'enable_power_monitoring': True
        },
        'storage': {
            'database_path': config.get('storage', 'database_path', 'scheduler.db'),
            'checkpoint_dir': config.get('storage', 'checkpoint_dir', 'checkpoints')
        }
    }
    
    scheduler = GPUScheduler(policy=policy, config=scheduler_config)
    
    # IMPORTANT: Replace scheduler's database with our shared instance
    scheduler.database = database
    
    # Store in app config for demo API
    app.config['scheduler'] = scheduler
    app.config['database'] = database
    app.config['gpu_monitor'] = gpu_monitor
    
    # Start monitoring
    gpu_monitor.start()
    
    # Start scheduler
    scheduler.start()


# Web routes

@app.route('/')
def index():
    """Dashboard homepage."""
    return render_template('index.html')


@app.route('/jobs')
def jobs_page():
    """Jobs page."""
    return render_template('jobs.html')


@app.route('/gpus')
def gpus_page():
    """GPUs page."""
    return render_template('gpus.html')


@app.route('/metrics')
def metrics_page():
    """Metrics page."""
    return render_template('metrics.html')


# API endpoints

@app.route('/api/jobs', methods=['GET', 'POST'])
def api_jobs():
    """Get all jobs or submit new job."""
    try:
        if request.method == 'POST':
            # Submit new job
            data = request.get_json()
            
            try:
                job_id = scheduler.submit_job(
                    job_id=data.get('job_id'),
                    user=data['user'],
                    command=data['command'],
                    gpu_count=data.get('gpu_count', 1),
                    priority=data.get('priority', 5),
                    estimated_duration=data.get('estimated_duration'),
                )
                
                job = scheduler.get_job_status(job_id)
                return jsonify(job if job else {'error': 'Job not found'}), 201
                
            except Exception as e:
                return jsonify({'error': str(e)}), 400
        
        else:
            # Get all jobs
            user = request.args.get('user')
            status = request.args.get('status')
            limit = int(request.args.get('limit', 100))
            
            if database:
                jobs = database.get_jobs(user=user, status=status, limit=limit)
                return jsonify(jobs)
            return jsonify([])
    except Exception as e:
        return jsonify({'error': str(e), 'jobs': []}), 200


@app.route('/api/jobs/<job_id>', methods=['GET'])
def api_job(job_id: str):
    """Get specific job."""
    job = scheduler.get_job_status(job_id)
    
    if job:
        return jsonify(job)
    else:
        # Try database
        job = database.load_job(job_id)
        if job:
            return jsonify(job.to_dict())
        return jsonify({'error': 'Job not found'}), 404


@app.route('/api/jobs/<job_id>/pause', methods=['POST'])
def api_pause_job(job_id: str):
    """Pause a job."""
    try:
        scheduler.pause_job(job_id)
        job = scheduler.get_job_status(job_id)
        return jsonify(job if job else {'error': 'Job not found'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/jobs/<job_id>/resume', methods=['POST'])
def api_resume_job(job_id: str):
    """Resume a job."""
    try:
        scheduler.resume_job(job_id)
        job = scheduler.get_job_status(job_id)
        return jsonify(job if job else {'error': 'Job not found'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/jobs/<job_id>/cancel', methods=['POST'])
def api_cancel_job(job_id: str):
    """Cancel a job."""
    try:
        force = request.args.get('force', 'false').lower() == 'true'
        scheduler.cancel_job(job_id)
        job = scheduler.get_job_status(job_id)
        return jsonify(job if job else {'error': 'Job not found'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/gpus', methods=['GET'])
def api_gpus():
    """Get GPU status."""
    try:
        if gpu_monitor:
            gpus = gpu_monitor.get_all_gpus()
            return jsonify([gpu.to_dict() for gpu in gpus])
        return jsonify([])
    except Exception as e:
        return jsonify({'error': str(e), 'gpus': []}), 200


@app.route('/api/gpus/<int:gpu_id>', methods=['GET'])
def api_gpu(gpu_id: int):
    """Get specific GPU status."""
    if gpu_monitor:
        gpu = gpu_monitor.get_gpu_info(gpu_id)
        if gpu:
            return jsonify(gpu.to_dict())
    return jsonify({'error': 'GPU not found'}), 404


@app.route('/api/metrics', methods=['GET'])
def api_metrics():
    """Get metrics."""
    try:
        metric_type = request.args.get('type')
        metric_name = request.args.get('name')
        job_id = request.args.get('job_id')
        gpu_id = request.args.get('gpu_id', type=int)
        limit = int(request.args.get('limit', 1000))
        
        if database:
            metrics = database.get_metrics(
                metric_type=metric_type,
                metric_name=metric_name,
                job_id=job_id,
                gpu_id=gpu_id,
                limit=limit,
            )
            return jsonify(metrics)
        return jsonify([])
    except Exception as e:
        return jsonify({'error': str(e), 'metrics': []}), 200


@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Get statistics."""
    job_stats = database.get_job_statistics()
    gpu_metrics = gpu_monitor.get_metrics() if gpu_monitor else {}
    
    return jsonify({
        'jobs': job_stats,
        'gpus': gpu_metrics,
        'scheduler': {
            'policy': scheduler.policy.__class__.__name__ if scheduler else 'unknown',
            'running': scheduler._running if scheduler else False,
        }
    })


@app.route('/api/health', methods=['GET'])
def api_health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'scheduler_running': scheduler._running if scheduler else False,
        'gpu_monitoring': gpu_monitor is not None,
    })


def run_server(host: str = '0.0.0.0', port: int = 5000, debug: bool = False):
    """Run Flask server.
    
    Args:
        host: Host address
        port: Port number
        debug: Debug mode
    """
    init_scheduler()
    app.run(host=host, port=port, debug=debug, threaded=True)


if __name__ == '__main__':
    host = config.get('web', 'host', '0.0.0.0')
    port = config.get('web', 'port', 5000)
    debug = config.get('web', 'debug', False)
    
    run_server(host=host, port=port, debug=debug)
