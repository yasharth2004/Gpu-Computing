"""Job control commands."""
import click
import requests


@click.command()
@click.argument('job_id')
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def pause(job_id: str, server: str):
    """Pause a running job.
    
    Example:
        gpu-scheduler pause job-abc123
    """
    try:
        response = requests.post(f'{server}/api/jobs/{job_id}/pause', timeout=5)
        response.raise_for_status()
        
        result = response.json()
        click.echo(click.style(f"✓ Job {job_id} paused successfully!", fg='green'))
        click.echo(f"Status: {result['status']}")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))


@click.command()
@click.argument('job_id')
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def resume(job_id: str, server: str):
    """Resume a paused job.
    
    Example:
        gpu-scheduler resume job-abc123
    """
    try:
        response = requests.post(f'{server}/api/jobs/{job_id}/resume', timeout=5)
        response.raise_for_status()
        
        result = response.json()
        click.echo(click.style(f"✓ Job {job_id} resumed successfully!", fg='green'))
        click.echo(f"Status: {result['status']}")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))


@click.command()
@click.argument('job_id')
@click.option('--force', is_flag=True, help='Force kill without graceful shutdown')
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def cancel(job_id: str, force: bool, server: str):
    """Cancel a job.
    
    Example:
        gpu-scheduler cancel job-abc123
        gpu-scheduler cancel job-abc123 --force
    """
    try:
        url = f'{server}/api/jobs/{job_id}/cancel'
        if force:
            url += '?force=true'
        
        response = requests.post(url, timeout=5)
        response.raise_for_status()
        
        result = response.json()
        click.echo(click.style(f"✓ Job {job_id} cancelled successfully!", fg='green'))
        click.echo(f"Status: {result['status']}")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))
