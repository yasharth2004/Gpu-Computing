"""Status and monitoring commands."""
import click
import requests
from tabulate import tabulate


@click.command()
@click.argument('job_id', required=False)
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def status(job_id: str, server: str):
    """Get status of a specific job or all jobs.
    
    Example:
        gpu-scheduler status job-abc123
        gpu-scheduler status  # Show all jobs
    """
    try:
        if job_id:
            # Get specific job
            response = requests.get(f'{server}/api/jobs/{job_id}', timeout=5)
            response.raise_for_status()
            
            job = response.json()
            
            click.echo(f"\n{click.style('Job Details', bold=True)}")
            click.echo(f"{'─' * 60}")
            click.echo(f"Job ID:       {click.style(job['job_id'], fg='cyan')}")
            click.echo(f"User:         {job['user']}")
            click.echo(f"Command:      {job['command']}")
            click.echo(f"Status:       {_format_status(job['status'])}")
            click.echo(f"Priority:     {job['priority']}")
            click.echo(f"GPUs:         {job['gpu_count']}")
            
            if job.get('gpu_ids'):
                click.echo(f"GPU IDs:      {', '.join(map(str, job['gpu_ids']))}")
            
            if job.get('submit_time'):
                click.echo(f"Submitted:    {job['submit_time']}")
            if job.get('start_time'):
                click.echo(f"Started:      {job['start_time']}")
            if job.get('end_time'):
                click.echo(f"Ended:        {job['end_time']}")
            
            click.echo(f"{'─' * 60}\n")
        else:
            # List all jobs
            list_jobs.callback(server=server)
            
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))


@click.command()
@click.option('--user', '-u', default=None, help='Filter by user')
@click.option('--status-filter', '-s', default=None, help='Filter by status')
@click.option('--limit', '-l', default=20, help='Number of jobs to show')
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def list_jobs(user: str, status_filter: str, limit: int, server: str):
    """List all jobs in the scheduler.
    
    Example:
        gpu-scheduler list --user alice
        gpu-scheduler list --status running
    """
    try:
        params = {'limit': limit}
        if user:
            params['user'] = user
        if status_filter:
            params['status'] = status_filter
        
        response = requests.get(f'{server}/api/jobs', params=params, timeout=5)
        response.raise_for_status()
        
        jobs = response.json()
        
        if not jobs:
            click.echo(click.style("No jobs found.", fg='yellow'))
            return
        
        # Prepare table data
        table_data = []
        for job in jobs:
            table_data.append([
                job['job_id'][:12],
                job['user'],
                job['command'][:40] + ('...' if len(job['command']) > 40 else ''),
                _format_status_compact(job['status']),
                job['priority'],
                job['gpu_count'],
                job.get('submit_time', '')[:19] if job.get('submit_time') else '',
            ])
        
        headers = ['Job ID', 'User', 'Command', 'Status', 'Priority', 'GPUs', 'Submitted']
        
        click.echo(f"\n{click.style('Job List', bold=True)}")
        click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
        click.echo(f"\nTotal: {len(jobs)} jobs\n")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))


@click.command()
@click.option('--server', default='http://localhost:5000', help='Scheduler server URL')
def gpus(server: str):
    """Show GPU status and utilization.
    
    Example:
        gpu-scheduler gpus
    """
    try:
        response = requests.get(f'{server}/api/gpus', timeout=5)
        response.raise_for_status()
        
        gpus_data = response.json()
        
        if not gpus_data:
            click.echo(click.style("No GPUs found.", fg='yellow'))
            return
        
        # Prepare table data
        table_data = []
        for gpu in gpus_data:
            memory_used_gb = gpu['used_memory'] / (1024**3)
            memory_total_gb = gpu['total_memory'] / (1024**3)
            memory_pct = (gpu['used_memory'] / gpu['total_memory'] * 100) if gpu['total_memory'] > 0 else 0
            
            status_icon = '✓' if gpu['available'] else '✗'
            status_color = 'green' if gpu['available'] else 'red'
            
            table_data.append([
                gpu['gpu_id'],
                gpu['name'][:30],
                click.style(f"{status_icon}", fg=status_color),
                f"{gpu['utilization']:.1f}%",
                f"{memory_used_gb:.1f}/{memory_total_gb:.1f} GB ({memory_pct:.0f}%)",
                f"{gpu['temperature']}°C",
                len(gpu.get('processes', [])),
            ])
        
        headers = ['ID', 'Name', 'Available', 'GPU Util', 'Memory', 'Temp', 'Processes']
        
        click.echo(f"\n{click.style('GPU Status', bold=True)}")
        click.echo(tabulate(table_data, headers=headers, tablefmt='simple'))
        click.echo(f"\nTotal GPUs: {len(gpus_data)}\n")
        
    except requests.exceptions.ConnectionError:
        click.echo(click.style("✗ Error: Cannot connect to scheduler server", fg='red'))
    except requests.exceptions.RequestException as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))


def _format_status(status: str) -> str:
    """Format status with color."""
    colors = {
        'queued': 'yellow',
        'running': 'green',
        'paused': 'cyan',
        'completed': 'blue',
        'failed': 'red',
        'cancelled': 'magenta',
    }
    return click.style(status.upper(), fg=colors.get(status, 'white'), bold=True)


def _format_status_compact(status: str) -> str:
    """Format status compact version."""
    colors = {
        'queued': 'yellow',
        'running': 'green',
        'paused': 'cyan',
        'completed': 'blue',
        'failed': 'red',
        'cancelled': 'magenta',
    }
    return click.style(status[:7], fg=colors.get(status, 'white'))
