"""GPU monitoring - Cross-platform support for NVIDIA and Apple Silicon GPUs."""
import threading
import time
import platform
import subprocess
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

# Try importing NVIDIA monitoring library
try:
    import pynvml
    PYNVML_AVAILABLE = True
except ImportError:
    PYNVML_AVAILABLE = False

# Detect platform
IS_MACOS = platform.system() == 'Darwin'
IS_WINDOWS = platform.system() == 'Windows'
IS_LINUX = platform.system() == 'Linux'

# Detect Apple Silicon
IS_APPLE_SILICON = IS_MACOS and platform.machine() == 'arm64'


@dataclass
class GPUInfo:
    """GPU information."""
    
    gpu_id: int
    name: str
    total_memory: int  # bytes
    free_memory: int  # bytes
    used_memory: int  # bytes
    utilization: float  # percentage (0-100)
    temperature: int  # Celsius
    power_usage: float  # Watts
    available: bool = True
    processes: List[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.processes is None:
            self.processes = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'gpu_id': self.gpu_id,
            'name': self.name,
            'total_memory': self.total_memory,
            'free_memory': self.free_memory,
            'used_memory': self.used_memory,
            'memory_utilization': (self.used_memory / self.total_memory * 100) if self.total_memory > 0 else 0,
            'utilization': self.utilization,
            'temperature': self.temperature,
            'power_usage': self.power_usage,
            'available': self.available,
            'processes': self.processes,
        }


class GPUMonitor:
    """Monitor GPU status - Cross-platform (NVIDIA and Apple Silicon)."""
    
    def __init__(self, monitor_interval: float = 1.0):
        """Initialize GPU monitor.
        
        Args:
            monitor_interval: Monitoring interval in seconds
        """
        self.monitor_interval = monitor_interval
        self._stop_event = threading.Event()
        self._monitor_thread: Optional[threading.Thread] = None
        self._gpu_info: List[GPUInfo] = []
        self._lock = threading.Lock()
        self._initialized = False
        self._gpu_type = None  # 'nvidia', 'apple', or None
        
        # Detect GPU type and initialize
        self._detect_and_initialize()
    
    def _detect_and_initialize(self) -> None:
        """Detect GPU type and initialize appropriate monitoring."""
        # Try NVIDIA GPUs first
        if PYNVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                self._device_count = pynvml.nvmlDeviceGetCount()
                if self._device_count > 0:
                    self._initialized = True
                    self._gpu_type = 'nvidia'
                    print(f"✓ Detected {self._device_count} NVIDIA GPU(s)")
                    return
            except Exception as e:
                print(f"NVIDIA GPU detection failed: {e}")
        
        # Try Apple Silicon GPU
        if IS_APPLE_SILICON:
            try:
                gpu_info = self._detect_apple_gpu()
                if gpu_info:
                    self._initialized = True
                    self._gpu_type = 'apple'
                    self._device_count = 1
                    print(f"✓ Detected Apple Silicon GPU: {gpu_info['name']}")
                    return
            except Exception as e:
                print(f"Apple GPU detection failed: {e}")
        
        # No GPU detected
        print("⚠ No GPU detected. Running in CPU-only mode.")
        self._initialized = False
        self._device_count = 0
    
    def _detect_apple_gpu(self) -> Optional[Dict[str, Any]]:
        """Detect Apple Silicon GPU using system_profiler."""
        try:
            result = subprocess.run(
                ['system_profiler', 'SPDisplaysDataType'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                output = result.stdout
                
                # Parse GPU info
                if 'Apple M' in output or 'Apple' in output:
                    lines = output.split('\n')
                    gpu_info = {}
                    
                    for i, line in enumerate(lines):
                        if 'Chipset Model:' in line:
                            gpu_info['name'] = line.split(':')[1].strip()
                        if 'Total Number of Cores:' in line:
                            gpu_info['cores'] = int(line.split(':')[1].strip())
                        if 'Metal Support:' in line or 'Metal' in line:
                            gpu_info['metal_support'] = True
                    
                    if 'name' in gpu_info:
                        return gpu_info
            
            return None
        except Exception as e:
            print(f"Error detecting Apple GPU: {e}")
            return None
    
    def start(self) -> None:
        """Start monitoring."""
        if not self._initialized:
            print("⚠ GPU monitoring not available - No compatible GPU detected")
            return
        
        print(f"🚀 Starting {self._gpu_type.upper()} GPU monitoring...")
        self._stop_event.clear()
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def stop(self) -> None:
        """Stop monitoring."""
        self._stop_event.set()
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5)
    
    def _monitor_loop(self) -> None:
        """Monitoring loop."""
        while not self._stop_event.is_set():
            try:
                self._update_gpu_info()
            except Exception as e:
                print(f"Error in GPU monitoring: {e}")
            
            time.sleep(self.monitor_interval)
    
    def _update_gpu_info(self) -> None:
        """Update GPU information based on detected GPU type."""
        if not self._initialized:
            return
        
        if self._gpu_type == 'nvidia':
            self._update_nvidia_gpu_info()
        elif self._gpu_type == 'apple':
            self._update_apple_gpu_info()
    
    def _update_nvidia_gpu_info(self) -> None:
        """Update NVIDIA GPU information using pynvml."""
        gpu_info_list = []
        
        # Ensure NVML is initialized (may need re-init after errors)
        try:
            pynvml.nvmlDeviceGetCount()
        except:
            try:
                pynvml.nvmlInit()
            except:
                return
        
        for i in range(self._device_count):
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                
                # Get device name
                name = pynvml.nvmlDeviceGetName(handle)
                if isinstance(name, bytes):
                    name = name.decode('utf-8')
                
                # Get memory info
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                
                # Get utilization
                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                
                # Get temperature
                try:
                    temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                except:
                    temp = 0
                
                # Get power usage
                try:
                    power = pynvml.nvmlDeviceGetPowerUsage(handle) / 1000.0  # Convert to Watts
                except:
                    power = 0.0
                
                # Get running processes
                processes = []
                try:
                    procs = pynvml.nvmlDeviceGetComputeRunningProcesses(handle)
                    for proc in procs:
                        processes.append({
                            'pid': proc.pid,
                            'used_memory': proc.usedGpuMemory,
                        })
                except:
                    pass
                
                gpu_info = GPUInfo(
                    gpu_id=i,
                    name=name,
                    total_memory=mem_info.total,
                    free_memory=mem_info.free,
                    used_memory=mem_info.used,
                    utilization=float(util.gpu),
                    temperature=temp,
                    power_usage=power,
                    available=len(processes) == 0,
                    processes=processes,
                )
                
                gpu_info_list.append(gpu_info)
                
            except Exception as e:
                import traceback
                error_msg = str(e) if str(e) else type(e).__name__
                # Create a default GPU info if we have no data yet
                if not self._gpu_info or i >= len(self._gpu_info):
                    # Add minimal info so the system knows the GPU exists
                    gpu_info_list.append(GPUInfo(
                        gpu_id=i,
                        name="NVIDIA GPU (Limited Info)",
                        total_memory=0,
                        free_memory=0,
                        used_memory=0,
                        utilization=0.0,
                        temperature=0,
                        power_usage=0.0,
                        available=True,
                        processes=[],
                    ))
                else:
                    # Keep the last known good info
                    gpu_info_list.append(self._gpu_info[i])
                
                # Only print error occasionally to avoid spam
                if not hasattr(self, '_error_count'):
                    self._error_count = 0
                self._error_count += 1
                if self._error_count % 10 == 1:  # Print every 10th error
                    print(f"Error reading NVIDIA GPU {i}: {error_msg} (errors: {self._error_count})")
        
        # Only update if we got some valid data
        if gpu_info_list:
            with self._lock:
                self._gpu_info = gpu_info_list
    
    def _update_apple_gpu_info(self) -> None:
        """Update Apple Silicon GPU information."""
        try:
            # Get GPU activity and memory using powermetrics
            # Note: powermetrics requires sudo, so we'll use ioreg and vm_stat as alternatives
            gpu_info_list = []
            
            # Get basic GPU info
            gpu_data = self._detect_apple_gpu()
            if not gpu_data:
                return
            
            # Get memory info using vm_stat
            memory_info = self._get_apple_memory_info()
            
            # Get GPU utilization (estimated from Metal activity)
            gpu_util = self._get_apple_gpu_utilization()
            
            # Create GPU info
            gpu_info = GPUInfo(
                gpu_id=0,
                name=gpu_data.get('name', 'Apple Silicon GPU'),
                total_memory=memory_info.get('total', 8 * 1024 * 1024 * 1024),  # Default 8GB
                free_memory=memory_info.get('free', 0),
                used_memory=memory_info.get('used', 0),
                utilization=gpu_util,
                temperature=self._get_apple_temperature(),
                power_usage=0.0,  # Not easily available without sudo
                available=True,
                processes=[],
            )
            
            gpu_info_list.append(gpu_info)
            
            with self._lock:
                self._gpu_info = gpu_info_list
                
        except Exception as e:
            print(f"Error reading Apple GPU: {e}")
    
    def _get_apple_memory_info(self) -> Dict[str, int]:
        """Get memory information on macOS."""
        try:
            result = subprocess.run(['vm_stat'], capture_output=True, text=True, timeout=2)
            if result.returncode == 0:
                output = result.stdout
                lines = output.split('\n')
                
                page_size = 4096  # Default page size
                for line in lines:
                    if 'page size of' in line:
                        page_size = int(line.split()[-2])
                
                # Parse memory statistics
                free_pages = 0
                active_pages = 0
                inactive_pages = 0
                wired_pages = 0
                
                for line in lines:
                    if 'Pages free:' in line:
                        free_pages = int(line.split(':')[1].strip().rstrip('.'))
                    elif 'Pages active:' in line:
                        active_pages = int(line.split(':')[1].strip().rstrip('.'))
                    elif 'Pages inactive:' in line:
                        inactive_pages = int(line.split(':')[1].strip().rstrip('.'))
                    elif 'Pages wired down:' in line:
                        wired_pages = int(line.split(':')[1].strip().rstrip('.'))
                
                total_memory = (free_pages + active_pages + inactive_pages + wired_pages) * page_size
                free_memory = free_pages * page_size
                used_memory = total_memory - free_memory
                
                return {
                    'total': total_memory,
                    'free': free_memory,
                    'used': used_memory
                }
        except Exception as e:
            print(f"Error getting Apple memory info: {e}")
        
        # Return defaults if failed
        return {
            'total': 8 * 1024 * 1024 * 1024,  # 8GB default
            'free': 4 * 1024 * 1024 * 1024,
            'used': 4 * 1024 * 1024 * 1024
        }
    
    def _get_apple_gpu_utilization(self) -> float:
        """Estimate GPU utilization on Apple Silicon.
        
        Returns estimated utilization between 0-100.
        Since we can't easily get real GPU utilization without sudo powermetrics,
        we'll return a moderate estimate based on system activity.
        """
        try:
            # Check if there are GPU-intensive processes running
            result = subprocess.run(
                ['ps', 'aux'],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode == 0:
                # Look for common GPU-intensive applications
                gpu_apps = ['python', 'tensorflow', 'pytorch', 'blender', 'unity', 'metal']
                output = result.stdout.lower()
                
                count = sum(1 for app in gpu_apps if app in output)
                # Estimate: 0-20% per GPU-intensive process (capped at 100%)
                return min(count * 15.0, 100.0)
        except Exception:
            pass
        
        # Return conservative estimate
        return 25.0
    
    def _get_apple_temperature(self) -> int:
        """Get Apple Silicon temperature estimate.
        
        Returns temperature in Celsius. Real temperature requires special tools.
        """
        # Without special tools, we can't get real temperature
        # Return safe operational temperature estimate
        return 45  # Conservative estimate
    
    def get_gpu_info(self, gpu_id: Optional[int] = None) -> Optional[GPUInfo]:
        """Get GPU information.
        
        Args:
            gpu_id: GPU ID or None for all GPUs
            
        Returns:
            GPU info or None
        """
        with self._lock:
            if gpu_id is not None:
                for gpu in self._gpu_info:
                    if gpu.gpu_id == gpu_id:
                        return gpu
                return None
            return self._gpu_info.copy() if self._gpu_info else None
    
    def get_all_gpus(self) -> List[GPUInfo]:
        """Get all GPU information.
        
        Returns:
            List of GPU info
        """
        with self._lock:
            return self._gpu_info.copy()
    
    def get_available_gpus(self, min_free_memory: int = 0) -> List[int]:
        """Get list of available GPU IDs.
        
        Args:
            min_free_memory: Minimum free memory required in bytes
            
        Returns:
            List of available GPU IDs
        """
        with self._lock:
            available = []
            for gpu in self._gpu_info:
                if gpu.available and gpu.free_memory >= min_free_memory:
                    available.append(gpu.gpu_id)
            return available
    
    def get_gpu_count(self) -> int:
        """Get total number of GPUs.
        
        Returns:
            GPU count
        """
        return self._device_count
    
    def get_gpu_type(self) -> Optional[str]:
        """Get GPU type.
        
        Returns:
            'nvidia', 'apple', or None
        """
        return self._gpu_type
    
    def is_gpu_available(self, gpu_id: int) -> bool:
        """Check if GPU is available.
        
        Args:
            gpu_id: GPU ID
            
        Returns:
            True if available
        """
        gpu_info = self.get_gpu_info(gpu_id)
        return gpu_info.available if gpu_info else False
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get monitoring metrics.
        
        Returns:
            Dictionary of metrics
        """
        with self._lock:
            total_memory = sum(gpu.total_memory for gpu in self._gpu_info)
            used_memory = sum(gpu.used_memory for gpu in self._gpu_info)
            avg_utilization = sum(gpu.utilization for gpu in self._gpu_info) / len(self._gpu_info) if self._gpu_info else 0
            avg_temperature = sum(gpu.temperature for gpu in self._gpu_info) / len(self._gpu_info) if self._gpu_info else 0
            
            return {
                'timestamp': datetime.now().isoformat(),
                'gpu_count': len(self._gpu_info),
                'gpu_type': self._gpu_type,
                'platform': platform.system(),
                'total_memory': total_memory,
                'used_memory': used_memory,
                'free_memory': total_memory - used_memory,
                'avg_utilization': avg_utilization,
                'avg_temperature': avg_temperature,
                'gpus': [gpu.to_dict() for gpu in self._gpu_info],
            }
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
        if self._initialized and PYNVML_AVAILABLE and self._gpu_type == 'nvidia':
            try:
                pynvml.nvmlShutdown()
            except:
                pass
    
    def __del__(self):
        """Cleanup."""
        self.stop()
        if self._initialized and PYNVML_AVAILABLE and self._gpu_type == 'nvidia':
            try:
                pynvml.nvmlShutdown()
            except:
                pass
