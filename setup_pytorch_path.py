"""
Add D:\python_packages to Python path so torch can be imported
Run this before starting the scheduler
"""
import sys
import os

# Add D:\python_packages to the beginning of sys.path
pytorch_path = r"D:\python_packages"
if pytorch_path not in sys.path:
    sys.path.insert(0, pytorch_path)
    print(f"✅ Added {pytorch_path} to Python path")

# Verify torch can be imported
try:
    import torch
    print(f"✅ PyTorch {torch.__version__} loaded successfully")
    print(f"✅ CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"✅ GPU Device: {torch.cuda.get_device_name(0)}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
except ImportError as e:
    print(f"❌ Error importing torch: {e}")
    print(f"⚠️ Make sure PyTorch installation completed successfully")
