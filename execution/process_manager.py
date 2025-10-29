"""Process manager for job execution."""
import os
import subprocess
import signal
import platform
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime

# Check if running on Windows
IS_WINDOWS = platform.system() == 'Windows'


@dataclass
class ProcessHandle:
    """Process handle information."""
    
    process: subprocess.Popen
    pid: int
    gpu_ids: List[int]
    command: str
    status: str = "running"  # running, paused, stopped
    stdout_path: Optional[str] = None
    stderr_path: Optional[str] = None
    stdout_file: Optional[Any] = None
    stderr_file: Optional[Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'pid': self.pid,
            'gpu_ids': self.gpu_ids,
            'command': self.command,
            'status': self.status,
            'returncode': self.process.returncode,
        }


class ProcessManager:
    """Manage job processes."""
    
    def __init__(self):
        """Initialize process manager."""
        self._processes: Dict[int, ProcessHandle] = {}  # pid -> ProcessHandle
    
    def launch_process(
        self,
        command: str,
        gpu_ids: List[int],
        working_dir: Optional[str] = None,
        env_vars: Optional[Dict[str, str]] = None,
    ) -> ProcessHandle:
        """Launch a new process.
        
        Args:
            command: Command to execute
            gpu_ids: List of GPU IDs to assign
            working_dir: Working directory
            env_vars: Additional environment variables
            
        Returns:
            Process handle
        """
        # Prepare environment
        env = os.environ.copy()
        
        # Add PyTorch from D: drive to Python path
        pytorch_path = r"D:\python_packages"
        if os.path.exists(pytorch_path):
            if 'PYTHONPATH' in env:
                env['PYTHONPATH'] = f"{pytorch_path};{env['PYTHONPATH']}"
            else:
                env['PYTHONPATH'] = pytorch_path
        
        # Set TEMP directories to D: drive to avoid space issues
        env['TEMP'] = r"D:\temp"
        env['TMP'] = r"D:\temp"
        env['TMPDIR'] = r"D:\temp"
        
        # Set CUDA_VISIBLE_DEVICES
        if gpu_ids:
            env['CUDA_VISIBLE_DEVICES'] = ','.join(map(str, gpu_ids))
        else:
            env['CUDA_VISIBLE_DEVICES'] = ''
        
        # Add custom environment variables
        if env_vars:
            env.update(env_vars)
        
        # Create log directory if needed
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # Create log files for this process
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        log_file_base = os.path.join(log_dir, f"job_{timestamp}_{os.getpid()}")
        stdout_path = f"{log_file_base}_stdout.log"
        stderr_path = f"{log_file_base}_stderr.log"
        # Open in text mode with utf-8 encoding to avoid encoding errors
        stdout_file = open(stdout_path, 'w', encoding='utf-8', buffering=1)
        stderr_file = open(stderr_path, 'w', encoding='utf-8', buffering=1)
        
        # Parse command into argument list. Prefer passing a list to Popen
        # so we avoid shell=True on Windows which can cause signal/interrupt
        # propagation (KeyboardInterrupt) to child processes.
        import shlex
        cmd_args = None
        use_shell = False

        if isinstance(command, (list, tuple)):
            cmd_args = list(command)
        else:
            # If command starts with the current Python executable, split it
            # into [python_exe, script, ...] safely using that prefix.
            try:
                import sys as _sys
                python_exe = _sys.executable
            except Exception:
                python_exe = None

            if python_exe and command.startswith(python_exe):
                remainder = command[len(python_exe):].lstrip()
                # Simple split for remainder (script path + args)
                remainder_parts = shlex.split(remainder, posix=not IS_WINDOWS)
                cmd_args = [python_exe] + remainder_parts
            else:
                # Fallback: use shlex splitting (posix differences handled)
                cmd_args = shlex.split(command, posix=not IS_WINDOWS)
        
        # Launch process
        kwargs = {
            'shell': False,
            'env': env,
            'cwd': working_dir,
            'stdout': stdout_file,
            'stderr': stderr_file,
        }

        # On Windows, set creationflags to isolate child from parent's console
        if IS_WINDOWS and hasattr(subprocess, 'CREATE_NEW_PROCESS_GROUP'):
            kwargs['creationflags'] = subprocess.CREATE_NEW_PROCESS_GROUP
        
        # Only use preexec_fn on Unix systems
        if not IS_WINDOWS:
            kwargs['preexec_fn'] = os.setsid  # Create new process group
        
        process = subprocess.Popen(cmd_args, **kwargs)

        handle = ProcessHandle(
            process=process,
            pid=process.pid,
            gpu_ids=gpu_ids,
            command=command,
            status="running",
            stdout_path=stdout_path,
            stderr_path=stderr_path,
            stdout_file=stdout_file,
            stderr_file=stderr_file,
        )
        
        self._processes[process.pid] = handle
        
        return handle
    
    def pause_process(self, pid: int) -> bool:
        """Pause a process (SIGSTOP).
        
        Args:
            pid: Process ID
            
        Returns:
            True if successful
        """
        if pid not in self._processes:
            return False
        
        if IS_WINDOWS:
            # Windows doesn't support pausing processes via signals
            print(f"Process pause not supported on Windows")
            return False
        
        try:
            # Send SIGSTOP to process group
            os.killpg(os.getpgid(pid), signal.SIGSTOP)
            self._processes[pid].status = "paused"
            return True
        except (OSError, ProcessLookupError):
            return False
    
    def resume_process(self, pid: int) -> bool:
        """Resume a process (SIGCONT).
        
        Args:
            pid: Process ID
            
        Returns:
            True if successful
        """
        if pid not in self._processes:
            return False
        
        if IS_WINDOWS:
            # Windows doesn't support resuming processes via signals
            print(f"Process resume not supported on Windows")
            return False
        
        try:
            # Send SIGCONT to process group
            os.killpg(os.getpgid(pid), signal.SIGCONT)
            self._processes[pid].status = "running"
            return True
        except (OSError, ProcessLookupError):
            return False
    
    def terminate_process(self, pid: int, timeout: int = 10) -> bool:
        """Terminate a process gracefully.
        
        Args:
            pid: Process ID
            timeout: Timeout in seconds
            
        Returns:
            True if successful
        """
        if pid not in self._processes:
            return False
        
        handle = self._processes[pid]
        
        try:
            if IS_WINDOWS:
                # On Windows, use terminate() and kill()
                handle.process.terminate()
                try:
                    handle.process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    handle.process.kill()
                    handle.process.wait(timeout=5)
            else:
                # On Unix, send SIGTERM to process group
                os.killpg(os.getpgid(pid), signal.SIGTERM)
                
                # Wait for termination
                try:
                    handle.process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    # Force kill with SIGKILL
                    os.killpg(os.getpgid(pid), signal.SIGKILL)
                    handle.process.wait(timeout=5)
            
            handle.status = "stopped"
            # Close any open log files
            try:
                if getattr(handle, 'stdout_file', None):
                    handle.stdout_file.close()
            except Exception:
                pass
            try:
                if getattr(handle, 'stderr_file', None):
                    handle.stderr_file.close()
            except Exception:
                pass
            if pid in self._processes:
                del self._processes[pid]
            return True
            
        except (OSError, ProcessLookupError):
            # Process already dead
            if pid in self._processes:
                del self._processes[pid]
            return True
    
    def kill_process(self, pid: int) -> bool:
        """Force kill a process (SIGKILL).
        
        Args:
            pid: Process ID
            
        Returns:
            True if successful
        """
        if pid not in self._processes:
            return False
        
        handle = self._processes[pid]
        
        try:
            if IS_WINDOWS:
                # On Windows, use kill()
                handle.process.kill()
                handle.process.wait(timeout=5)
            else:
                # Send SIGKILL to process group
                os.killpg(os.getpgid(pid), signal.SIGKILL)
                handle.process.wait(timeout=5)
            
            handle.status = "stopped"
            try:
                if getattr(handle, 'stdout_file', None):
                    handle.stdout_file.close()
            except Exception:
                pass
            try:
                if getattr(handle, 'stderr_file', None):
                    handle.stderr_file.close()
            except Exception:
                pass
            if pid in self._processes:
                del self._processes[pid]
            return True
        except (OSError, ProcessLookupError):
            # Process already dead
            if pid in self._processes:
                del self._processes[pid]
            return True
    
    def is_process_running(self, pid: int) -> bool:
        """Check if process is running.
        
        Args:
            pid: Process ID
            
        Returns:
            True if running
        """
        if pid not in self._processes:
            return False
        
        handle = self._processes[pid]
        returncode = handle.process.poll()
        
        if returncode is not None:
            # Process has terminated - update status but DON'T delete yet
            # Let the job manager retrieve the handle and check returncode first
            handle.status = "stopped"
            return False
        
        return True
    
    def get_process_handle(self, pid: int) -> Optional[ProcessHandle]:
        """Get process handle.
        
        Args:
            pid: Process ID
            
        Returns:
            Process handle or None
        """
        return self._processes.get(pid)
    
    def cleanup_process(self, pid: int) -> bool:
        """Remove process handle from tracking after it's been checked.
        
        Args:
            pid: Process ID
            
        Returns:
            True if cleaned up successfully
        """
        if pid in self._processes:
            handle = self._processes[pid]
            # Close files if present
            try:
                if getattr(handle, 'stdout_file', None):
                    handle.stdout_file.close()
            except Exception:
                pass
            try:
                if getattr(handle, 'stderr_file', None):
                    handle.stderr_file.close()
            except Exception:
                pass

            del self._processes[pid]
            return True
        return False
    
    def get_all_processes(self) -> List[ProcessHandle]:
        """Get all managed processes.
        
        Returns:
            List of process handles
        """
        return list(self._processes.values())
    
    def get_process_output(self, pid: int) -> Optional[Dict[str, str]]:
        """Get process output.
        
        Args:
            pid: Process ID
            
        Returns:
            Dictionary with stdout and stderr or None
        """
        if pid not in self._processes:
            return None

        handle = self._processes[pid]

        # Attempt to read last chunk from log files
        out = ''
        err = ''
        try:
            if getattr(handle, 'stdout_path', None) and os.path.exists(handle.stdout_path):
                with open(handle.stdout_path, 'r', encoding='utf-8', errors='replace') as f:
                    out = f.read()
        except Exception:
            out = ''

        try:
            if getattr(handle, 'stderr_path', None) and os.path.exists(handle.stderr_path):
                with open(handle.stderr_path, 'r', encoding='utf-8', errors='replace') as f:
                    err = f.read()
        except Exception:
            err = ''

        return {'stdout': out, 'stderr': err}
    
    def cleanup_finished_processes(self) -> None:
        """Remove finished processes."""
        finished_pids = []
        
        for pid, handle in self._processes.items():
            if handle.process.poll() is not None:
                finished_pids.append(pid)
        
        for pid in finished_pids:
            del self._processes[pid]
    
    def __len__(self) -> int:
        """Get number of managed processes."""
        return len(self._processes)
