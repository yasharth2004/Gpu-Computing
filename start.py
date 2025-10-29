#!/usr/bin/env python3
"""
Quick Start Script for GPU Job Scheduler
This script provides an interactive menu to start the system easily.
"""

import sys
import subprocess
import os

def print_header():
    """Print welcome header."""
    print("\n" + "=" * 60)
    print("🚀 GPU JOB SCHEDULER - QUICK START")
    print("=" * 60)
    print("\nYour NVIDIA GeForce RTX 3050 Laptop GPU (4GB) is ready!")
    print()

def print_menu():
    """Print main menu."""
    print("\nWhat would you like to do?")
    print()
    print("  1. 🌐 Start Web Dashboard (http://localhost:5000)")
    print("  2. 📊 View System Status")
    print("  3. ⚙️  Start Scheduler Only")
    print("  4. 💻 Open CLI Interface")
    print("  5. 📋 View Configuration")
    print("  6. 🧪 Run System Test")
    print("  7. 📖 View Documentation")
    print("  8. ❌ Exit")
    print()

def start_web_dashboard():
    """Start web dashboard."""
    print("\n🌐 Starting Web Dashboard...")
    print("   Access at: http://localhost:5000")
    print("   Press Ctrl+C to stop")
    print()
    try:
        subprocess.run([sys.executable, "main.py", "web", "--port", "5000"])
    except KeyboardInterrupt:
        print("\n✓ Web server stopped")

def view_status():
    """View system status."""
    print("\n📊 System Status:")
    print("=" * 60)
    subprocess.run([sys.executable, "test_gpu.py"])
    input("\nPress Enter to continue...")

def start_scheduler():
    """Start scheduler."""
    print("\n⚙️  Starting Scheduler...")
    print("   Press Ctrl+C to stop")
    print()
    try:
        subprocess.run([sys.executable, "main.py", "scheduler", "--policy", "fifo"])
    except KeyboardInterrupt:
        print("\n✓ Scheduler stopped")

def open_cli():
    """Open CLI interface."""
    print("\n💻 CLI Commands:")
    print("=" * 60)
    subprocess.run([sys.executable, "main.py", "cli", "--help"])
    print("\n📝 Example commands:")
    print('  python main.py cli submit "python train.py" --gpus 1')
    print('  python main.py cli status')
    print('  python main.py cli list')
    input("\nPress Enter to continue...")

def view_config():
    """View configuration."""
    print("\n📋 Configuration:")
    print("=" * 60)
    subprocess.run([sys.executable, "main.py", "config"])
    input("\nPress Enter to continue...")

def run_test():
    """Run system test."""
    print("\n🧪 Running System Test...")
    print("=" * 60)
    subprocess.run([sys.executable, "test_full_system.py"])
    input("\nPress Enter to continue...")

def view_docs():
    """View documentation."""
    print("\n📖 Documentation:")
    print("=" * 60)
    
    docs = [
        ("System Repair Report", "SYSTEM_REPAIR_REPORT.md"),
        ("Quick Start Guide", "QUICKSTART.md"),
        ("Project Overview", "PROJECT_OVERVIEW.md"),
        ("Getting Started", "GETTING_STARTED.md"),
    ]
    
    for name, file in docs:
        if os.path.exists(file):
            print(f"✓ {name}: {file}")
        else:
            print(f"  {name}: {file} (not found)")
    
    print("\n💡 Key Features:")
    print("  - Web Dashboard for monitoring and control")
    print("  - Multiple scheduling policies (FIFO, Priority, Adaptive, Fairness)")
    print("  - GPU resource management (NVIDIA RTX 3050 4GB)")
    print("  - Job queue management with priorities")
    print("  - Real-time metrics and monitoring")
    print("  - CLI for automation and scripting")
    
    input("\nPress Enter to continue...")

def main():
    """Main menu loop."""
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print_header()
        print_menu()
        
        try:
            choice = input("Enter your choice (1-8): ").strip()
            
            if choice == '1':
                start_web_dashboard()
            elif choice == '2':
                view_status()
            elif choice == '3':
                start_scheduler()
            elif choice == '4':
                open_cli()
            elif choice == '5':
                view_config()
            elif choice == '6':
                run_test()
            elif choice == '7':
                view_docs()
            elif choice == '8':
                print("\n👋 Goodbye!")
                sys.exit(0)
            else:
                print("\n❌ Invalid choice. Please enter 1-8.")
                input("Press Enter to continue...")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("Press Enter to continue...")

if __name__ == '__main__':
    main()
