"""Configuration commands."""
import click
import json
from pathlib import Path


@click.group()
def config():
    """Manage scheduler configuration."""
    pass


@config.command()
@click.option('--file', '-f', default='config.json', help='Configuration file')
def show(file: str):
    """Show current configuration.
    
    Example:
        gpu-scheduler config show
    """
    config_path = Path(file)
    
    if not config_path.exists():
        click.echo(click.style(f"Configuration file not found: {file}", fg='yellow'))
        click.echo("Using default configuration.")
        return
    
    try:
        with open(config_path, 'r') as f:
            config_data = json.load(f)
        
        click.echo(f"\n{click.style('Configuration', bold=True)}")
        click.echo(f"File: {config_path.absolute()}")
        click.echo("─" * 60)
        click.echo(json.dumps(config_data, indent=2))
        click.echo()
        
    except Exception as e:
        click.echo(click.style(f"✗ Error reading configuration: {e}", fg='red'))


@config.command()
@click.argument('key')
@click.argument('value')
@click.option('--file', '-f', default='config.json', help='Configuration file')
def set(key: str, value: str, file: str):
    """Set a configuration value.
    
    Example:
        gpu-scheduler config set scheduler.default_policy priority
    """
    config_path = Path(file)
    
    # Load existing config
    if config_path.exists():
        with open(config_path, 'r') as f:
            config_data = json.load(f)
    else:
        config_data = {}
    
    # Parse key (e.g., "scheduler.default_policy")
    keys = key.split('.')
    current = config_data
    
    for k in keys[:-1]:
        if k not in current:
            current[k] = {}
        current = current[k]
    
    # Try to parse value as JSON
    try:
        parsed_value = json.loads(value)
    except:
        parsed_value = value
    
    current[keys[-1]] = parsed_value
    
    # Save config
    try:
        with open(config_path, 'w') as f:
            json.dump(config_data, f, indent=2)
        
        click.echo(click.style(f"✓ Configuration updated: {key} = {parsed_value}", fg='green'))
        
    except Exception as e:
        click.echo(click.style(f"✗ Error saving configuration: {e}", fg='red'))


@config.command()
@click.argument('key')
@click.option('--file', '-f', default='config.json', help='Configuration file')
def get(key: str, file: str):
    """Get a configuration value.
    
    Example:
        gpu-scheduler config get scheduler.default_policy
    """
    config_path = Path(file)
    
    if not config_path.exists():
        click.echo(click.style(f"Configuration file not found: {file}", fg='yellow'))
        return
    
    try:
        with open(config_path, 'r') as f:
            config_data = json.load(f)
        
        # Parse key
        keys = key.split('.')
        current = config_data
        
        for k in keys:
            if k in current:
                current = current[k]
            else:
                click.echo(click.style(f"Key not found: {key}", fg='yellow'))
                return
        
        click.echo(f"{key} = {json.dumps(current, indent=2)}")
        
    except Exception as e:
        click.echo(click.style(f"✗ Error: {e}", fg='red'))
