#!/usr/bin/env python3
"""Main entry point for GPU Job Scheduler."""
import sys
import os
import argparse

# Add PyTorch from D: drive to Python path
pytorch_path = r"D:\python_packages"
if os.path.exists(pytorch_path) and pytorch_path not in sys.path:
    sys.path.insert(0, pytorch_path)
    print(f"✅ Added PyTorch from D: drive to Python path")

from scheduler.config import config


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='GPU Job Scheduler - Intelligent GPU resource management',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Start web server
  python main.py web --port 5000
  
  # Start scheduler only
  python main.py scheduler --policy fifo
  
  # Run CLI command
  python main.py cli submit "python train.py" --gpus 2
  
  # Show configuration
  python main.py config
''')
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Web server command
    web_parser = subparsers.add_parser('web', help='Start web dashboard')
    web_parser.add_argument('--host', default='0.0.0.0', help='Host address')
    web_parser.add_argument('--port', type=int, default=5000, help='Port number')
    web_parser.add_argument('--debug', action='store_true', help='Debug mode')
    
    # Scheduler command
    scheduler_parser = subparsers.add_parser('scheduler', help='Start scheduler')
    scheduler_parser.add_argument('--policy', default='fifo', 
                                   choices=['fifo', 'priority', 'adaptive', 'fairness'],
                                   help='Scheduling policy')
    scheduler_parser.add_argument('--config', help='Config file path')
    
    # CLI command
    cli_parser = subparsers.add_parser('cli', help='Run CLI command')
    cli_parser.add_argument('cli_args', nargs=argparse.REMAINDER, help='CLI arguments')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Show configuration')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'web':
        from web_dashboard.app import run_server
        print(f"Starting web server on {args.host}:{args.port}")
        run_server(host=args.host, port=args.port, debug=args.debug)
    
    elif args.command == 'scheduler':
        from scheduler.core import GPUScheduler
        from monitoring.gpu_monitor import GPUMonitor
        
        print(f"Starting scheduler with {args.policy} policy")
        
        if args.config:
            config.load_from_file(args.config)
        
        # Initialize components
        gpu_monitor = GPUMonitor()
        scheduler = GPUScheduler(policy_name=args.policy)
        
        # Start monitoring
        print("Starting GPU monitor...")
        gpu_monitor.start()
        
        # Start scheduler
        print("Starting scheduler...")
        scheduler.start()
        
        # Keep running
        try:
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down...")
            scheduler.stop()
            gpu_monitor.stop()
    
    elif args.command == 'cli':
        from cli.main import cli
        sys.argv = ['gpu-scheduler'] + args.cli_args
        cli()
    
    elif args.command == 'config':
        import json
        print(json.dumps(config.config, indent=2))
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
