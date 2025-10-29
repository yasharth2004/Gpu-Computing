"""Command-line interface for GPU Job Scheduler."""
import click
from cli.commands import submit, status, control, config_cmd

@click.group()
@click.version_option(version='1.0.0')
def cli():
    """GPU Job Scheduler - Command Line Interface
    
    Manage GPU jobs, monitor resources, and control scheduler.
    """
    pass

# Register commands
cli.add_command(submit.submit)
cli.add_command(status.status)
cli.add_command(status.list_jobs)
cli.add_command(status.gpus)
cli.add_command(control.pause)
cli.add_command(control.resume)
cli.add_command(control.cancel)
cli.add_command(config_cmd.config)

if __name__ == '__main__':
    cli()
