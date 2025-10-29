"""Quick demo script that actually uses GPU for work (runs 10-20 seconds)."""
import time
import sys
import os
import math

# Add PyTorch from D: drive to Python path
pytorch_path = r"D:\python_packages"
if os.path.exists(pytorch_path) and pytorch_path not in sys.path:
    sys.path.insert(0, pytorch_path)
    print(f"[OK] Added PyTorch from D: drive")

def stress_gpu():
    """Utilize GPU with PyTorch - does real matrix operations."""
    try:
        import torch
        
        if not torch.cuda.is_available():
            print("[WARNING] CUDA not available")
            return False
            
        device = torch.device('cuda')
        print(f"[GPU] Using GPU: {torch.cuda.get_device_name(0)}")
        print(f"[GPU] GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        
        # Warm up
        _ = torch.randn(100, 100, device=device)
        torch.cuda.synchronize()
        
        # Heavy GPU computation - large matrix operations
        print("[GPU] Starting intensive GPU computation...")
        size = 8000  # 8000x8000 matrices
        iterations = 12
        
        for i in range(iterations):
            # Create large matrices on GPU
            a = torch.randn(size, size, device=device, dtype=torch.float32)
            b = torch.randn(size, size, device=device, dtype=torch.float32)
            
            # Matrix multiplication (GPU intensive)
            c = torch.matmul(a, b)
            
            # Additional operations to keep GPU busy
            c = torch.relu(c)
            c = c + torch.randn_like(c)
            
            # Force GPU to finish
            torch.cuda.synchronize()
            
            # Check GPU utilization
            gpu_memory = torch.cuda.memory_allocated(0) / 1e9
            print(f"   [GPU] Iteration {i+1}/{iterations} | GPU Memory: {gpu_memory:.2f} GB")
            
            # Clear cache periodically
            if i % 3 == 0:
                torch.cuda.empty_cache()
            
            time.sleep(0.3)
        
        # Cleanup
        del a, b, c
        torch.cuda.empty_cache()
        
        print("[OK] GPU computation completed!")
        return True
        
    except ImportError:
        print("[ERROR] PyTorch not installed")
        return False
    except Exception as e:
        print(f"[ERROR] GPU error: {e}")
        import traceback
        traceback.print_exc()
        return False

def stress_cpu():
    """CPU fallback if GPU not available."""
    print("[CPU] Running CPU-intensive computation (fallback)...")
    iterations = 8
    for i in range(iterations):
        result = sum(math.sqrt(x) * math.sin(x) for x in range(800000))
        print(f"   [CPU] CPU iteration {i+1}/{iterations} complete")
        time.sleep(1)
    print("[OK] CPU work completed!")
    return False

def main():
    """Execute GPU job."""
    job_name = os.environ.get('JOB_NAME', 'GPU Job')
    
    print(f"\n{'='*60}")
    print(f"[START] Starting: {job_name}")
    print(f"[TIME] Time: {time.strftime('%H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # Check GPU assignment
    gpu_device = os.environ.get('CUDA_VISIBLE_DEVICES', None)
    if gpu_device and gpu_device != '':
        print(f"[GPU] GPU {gpu_device} assigned to this job")
    else:
        print("[CPU] No GPU assigned (CPU mode)")
    
    # Run computation
    start_time = time.time()
    
    if gpu_device and gpu_device != '':
        used_gpu = stress_gpu()
    else:
        used_gpu = False
    
    if not used_gpu:
        stress_cpu()
    
    total_time = time.time() - start_time
    
    print(f"\n{'='*60}")
    print(f"[OK] {job_name} COMPLETED!")
    print(f"[TIME] Total time: {total_time:.1f} seconds")
    print(f"[DEVICE] Device: {'GPU (RTX 3050)' if used_gpu else 'CPU'}")
    print(f"{'='*60}\n")
    
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n[WARNING] Job interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Job failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
