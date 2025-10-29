"""Job monitoring using psutil."""
import psutil
import threading
import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ProcessInfo:
    """Process information."""
    
    pid: int
    name: str
    status: str
    cpu_percent: float
    memory_percent: float
    memory_mb: float
    num_threads: int
    create_time: float
    running_time: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'pid': self.pid,
            'name': self.name,
            'status': self.status,
            'cpu_percent': self.cpu_percent,
            'memory_percent': self.memory_percent,
            'memory_mb': self.memory_mb,
            'num_threads': self.num_threads,
            'create_time': self.create_time,
            'running_time': self.running_time,
        }


class JobMonitor:
    """Monitor job processes using psutil."""
    
    def __init__(self, monitor_interval: float = 1.0):
        """Initialize job monitor.
        
        Args:
            monitor_interval: Monitoring interval in seconds
        """
        self.monitor_interval = monitor_interval
        self._stop_event = threading.Event()
        self._monitor_thread: Optional[threading.Thread] = None
        self._process_info: Dict[int, ProcessInfo] = {}  # pid -> ProcessInfo
        self._lock = threading.Lock()
        self._monitored_pids: set = set()
    
    def start(self) -> None:
        """Start monitoring."""
        self._stop_event.clear()
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def stop(self) -> None:
        """Stop monitoring."""
        self._stop_event.set()
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
    
    def add_process(self, pid: int) -> None:
        """Add process to monitor.
        
        Args:
            pid: Process ID
        """
        with self._lock:
            self._monitored_pids.add(pid)
    
    def remove_process(self, pid: int) -> None:
        """Remove process from monitoring.
        
        Args:
            pid: Process ID
        """
        with self._lock:
            self._monitored_pids.discard(pid)
            self._process_info.pop(pid, None)
    
    def _monitor_loop(self) -> None:
        """Monitoring loop."""
        while not self._stop_event.is_set():
            try:
                self._update_process_info()
            except Exception as e:
                print(f"Error in job monitoring: {e}")
            
            time.sleep(self.monitor_interval)
    
    def _update_process_info(self) -> None:
        """Update process information."""
        with self._lock:
            pids_to_monitor = self._monitored_pids.copy()
        
        updated_info = {}
        
        for pid in pids_to_monitor:
            try:
                process = psutil.Process(pid)
                
                # Get process info
                with process.oneshot():
                    name = process.name()
                    status = process.status()
                    cpu_percent = process.cpu_percent()
                    mem_info = process.memory_info()
                    memory_percent = process.memory_percent()
                    num_threads = process.num_threads()
                    create_time = process.create_time()
                
                running_time = time.time() - create_time
                memory_mb = mem_info.rss / (1024 * 1024)
                
                proc_info = ProcessInfo(
                    pid=pid,
                    name=name,
                    status=status,
                    cpu_percent=cpu_percent,
                    memory_percent=memory_percent,
                    memory_mb=memory_mb,
                    num_threads=num_threads,
                    create_time=create_time,
                    running_time=running_time,
                )
                
                updated_info[pid] = proc_info
                
            except psutil.NoSuchProcess:
                # Process no longer exists
                with self._lock:
                    self._monitored_pids.discard(pid)
            except psutil.AccessDenied:
                print(f"Access denied to process {pid}")
            except Exception as e:
                print(f"Error monitoring process {pid}: {e}")
        
        with self._lock:
            self._process_info = updated_info
    
    def get_process_info(self, pid: int) -> Optional[ProcessInfo]:
        """Get process information.
        
        Args:
            pid: Process ID
            
        Returns:
            Process info or None
        """
        with self._lock:
            return self._process_info.get(pid)
    
    def get_all_processes(self) -> List[ProcessInfo]:
        """Get all monitored processes.
        
        Returns:
            List of process info
        """
        with self._lock:
            return list(self._process_info.values())
    
    def is_process_running(self, pid: int) -> bool:
        """Check if process is running.
        
        Args:
            pid: Process ID
            
        Returns:
            True if running
        """
        try:
            process = psutil.Process(pid)
            return process.is_running() and process.status() != psutil.STATUS_ZOMBIE
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
    
    def get_process_children(self, pid: int) -> List[int]:
        """Get child process IDs.
        
        Args:
            pid: Parent process ID
            
        Returns:
            List of child PIDs
        """
        try:
            process = psutil.Process(pid)
            children = process.children(recursive=True)
            return [child.pid for child in children]
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return []
    
    def kill_process(self, pid: int, timeout: int = 5) -> bool:
        """Kill process and its children.
        
        Args:
            pid: Process ID
            timeout: Timeout in seconds
            
        Returns:
            True if killed successfully
        """
        try:
            process = psutil.Process(pid)
            
            # Get all children
            children = process.children(recursive=True)
            
            # Terminate all processes
            for child in children:
                try:
                    child.terminate()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            process.terminate()
            
            # Wait for termination
            gone, alive = psutil.wait_procs([process] + children, timeout=timeout)
            
            # Force kill if still alive
            for proc in alive:
                try:
                    proc.kill()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return True
            
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
        except Exception as e:
            print(f"Error killing process {pid}: {e}")
            return False
    
    def pause_process(self, pid: int) -> bool:
        """Pause process (SIGSTOP).
        
        Args:
            pid: Process ID
            
        Returns:
            True if paused successfully
        """
        try:
            process = psutil.Process(pid)
            process.suspend()
            
            # Suspend children
            for child in process.children(recursive=True):
                try:
                    child.suspend()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
        except Exception as e:
            print(f"Error pausing process {pid}: {e}")
            return False
    
    def resume_process(self, pid: int) -> bool:
        """Resume process (SIGCONT).
        
        Args:
            pid: Process ID
            
        Returns:
            True if resumed successfully
        """
        try:
            process = psutil.Process(pid)
            process.resume()
            
            # Resume children
            for child in process.children(recursive=True):
                try:
                    child.resume()
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return False
        except Exception as e:
            print(f"Error resuming process {pid}: {e}")
            return False
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get monitoring metrics.
        
        Returns:
            Dictionary of metrics
        """
        with self._lock:
            total_cpu = sum(proc.cpu_percent for proc in self._process_info.values())
            total_memory = sum(proc.memory_mb for proc in self._process_info.values())
            
            return {
                'timestamp': datetime.now().isoformat(),
                'monitored_processes': len(self._process_info),
                'total_cpu_percent': total_cpu,
                'total_memory_mb': total_memory,
                'processes': [proc.to_dict() for proc in self._process_info.values()],
            }
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
