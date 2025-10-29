"""Job submission commands."""
import click
import requests
import uuid
from typing import Optional


@click.command()
@click.argument('command')
@click.option('--gpus', '-g', default=1, help='Number of GPUs required')
@click.option('--priority', '-p', default=5, help='Job priority (1-10)')
@click.option('--user', '-u', default=None, help='Username (default: current user)')
@click.option('--duration', '-d', default=None, type=int, help='Estimated duration in seconds')
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def submit(command: str, gpus: int, priority: int, user: Optional[str], duration: Optional[int], server: str):
    """Submit a new job to the scheduler.
    
    Example:
        gpu-scheduler submit "python train.py" --gpus 2 --priority 8
    """
    import os
    if user is None:
        user = os.getenv('USER', 'default')
    
    # Generate job ID
    job_id = f"job-{uuid.uuid4().hex[:8]}"
    
    # Prepare job data
    job_data = {
        'job_id': job_id,
        'user': user,
        'command': command,
        'gpu_count': gpus,
        'priority': priority,
        'estimated_duration': duration,
    }
    
    try:
        response = requests.post(f'{server}/api/jobs', json=job_data, timeout=5)
        response.raise_for_status()
        
        result = response.json()
        click.echo(click.style(f"✓ Job submitted successfully!", fg='green'))
        click.echo(f"Job ID: {click.style(result['job_id'], fg='cyan')}")
        click.echo(f"Status: {result['status']}")
        click.echo(f"\nTrack your job: gpu-scheduler status {result['job_id']}")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
        click.echo(f"  Make sure scheduler is running at {server}")
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error submitting job: {e}", fg='red'))
