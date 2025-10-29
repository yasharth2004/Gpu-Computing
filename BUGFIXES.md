# GPU Scheduler - Bug Fixes Applied

## Date: October 3, 2025

## Summary
Fixed multiple runtime errors to get the GPU Job Scheduler web server running successfully.

---

## Issues Fixed

### 1. ✅ SQLAlchemy Reserved Attribute Name Conflict
**Error**: `sqlalchemy.exc.InvalidRequestError: Attribute name 'metadata' is reserved when using the Declarative API`

**Root Cause**: The `metadata` column name in database models conflicts with SQLAlchemy's reserved `metadata` attribute used by the declarative base.

**Files Changed**:
- `storage/models.py` - Renamed `metadata` columns to avoid conflicts:
  - `JobModel.metadata` → `JobModel.job_metadata`
  - `MetricModel.metadata` → `MetricModel.metric_metadata`
  - `UserModel.metadata` → `UserModel.user_metadata`
- `storage/database.py` - Updated all references to use new column names

**Solution**: Renamed all `metadata` columns to specific names (`job_metadata`, `metric_metadata`, `user_metadata`) while keeping the API-facing key as `metadata` in the `to_dict()` methods for compatibility.

---

### 2. ✅ Wrong Parameter Name in GPUScheduler
**Error**: `TypeError: GPUMonitor.__init__() got an unexpected keyword argument 'poll_interval'`

**Root Cause**: `GPUScheduler` was calling `GPUMonitor` with parameter `poll_interval`, but the actual parameter name is `monitor_interval`.

**Files Changed**:
- `scheduler/core.py` - Line 38

**Solution**: Changed `poll_interval=` to `monitor_interval=`

---

### 3. ✅ Wrong Parameter in JobManager Initialization
**Error**: `TypeError: argument should be a str or an os.PathLike object where __fspath__ returns a str, not 'GPUMonitor'`

**Root Cause**: `GPUScheduler` was passing `self.gpu_monitor` to `JobManager()`, but `JobManager` expects a `checkpoint_dir` string parameter.

**Files Changed**:
- `scheduler/core.py` - Line 41

**Solution**: Changed `JobManager(self.gpu_monitor)` to `JobManager(checkpoint_dir=self.config['storage'].get('checkpoint_dir', 'checkpoints'))`

---

### 4. ✅ Policy Instantiation in Web Dashboard
**Error**: `TypeError: GPUScheduler.__init__() got an unexpected keyword argument 'policy_name'`

**Root Cause**: `web_dashboard/app.py` was passing `policy_name='fifo'` (string) to `GPUScheduler`, but it expects a `SchedulingPolicy` object instance.

**Files Changed**:
- `web_dashboard/app.py` - Lines 1-41

**Solution**: 
1. Added imports for policy classes: `FIFOPolicy, PriorityPolicy, AdaptivePolicy, FairnessPolicy`
2. Created policy mapping dictionary to convert policy names to instances
3. Pass policy object instead of string to `GPUScheduler(policy=policy)`

---

### 5. ✅ Database Directory Creation
**Error**: `sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) unable to open database file`

**Root Cause**: SQLite database path used `~/.gpu_scheduler/jobs.db`, but the parent directory wasn't being created.

**Files Changed**:
- `storage/database.py` - Lines 1-31

**Solution**: 
1. Added `os.path.expanduser()` to handle `~` in paths
2. Added directory creation logic: `os.makedirs(db_dir, exist_ok=True)`

---

### 6. ✅ Wrong Method Call in Scheduler Loop
**Error**: `AttributeError: 'GPUMonitor' object has no attribute 'get_status'`

**Root Cause**: `scheduler/core.py` was calling `self.gpu_monitor.get_status()`, but the method doesn't exist. The correct method is `get_all_gpus()`.

**Files Changed**:
- `scheduler/core.py` - Line 238

**Solution**: Changed `get_status()` to `get_all_gpus()`

---

## Additional Improvements

### Deprecated Package Warning
**Warning**: `FutureWarning: The pynvml package is deprecated. Please install nvidia-ml-py instead`

**Files Changed**:
- `requirements.txt` - Line 4

**Solution**: Updated dependency from `pynvml>=11.5.0` to `nvidia-ml-py>=12.535.0`

---

## Testing Results

### ✅ Server Successfully Started
```bash
$ python main.py web --port 5000
Starting web server on 0.0.0.0:5000
 * Running on http://127.0.0.1:5000
 * Running on http://10.9.4.135:5000
```

### Expected Warnings (Non-Critical)
These warnings are expected on non-GPU systems:
- `Failed to initialize NVML: NVML Shared Library Not Found` - Normal on Mac without NVIDIA GPU
- `GPU monitoring not available` - Graceful fallback when no GPU present

---

## Files Modified Summary

1. **storage/models.py** - Fixed column name conflicts (3 models updated)
2. **storage/database.py** - Updated column references + added directory creation
3. **scheduler/core.py** - Fixed parameter names and method calls
4. **web_dashboard/app.py** - Fixed policy instantiation
5. **requirements.txt** - Updated to non-deprecated package

**Total Files Modified**: 5  
**Total Lines Changed**: ~30

---

## Current Status

✅ **Web Server**: Running on http://localhost:5000  
✅ **Database**: SQLite database created at `~/.gpu_scheduler/jobs.db`  
✅ **Scheduler**: Background scheduler thread running  
✅ **GPU Monitor**: Gracefully handling no-GPU environment  

---

## Next Steps

1. **Install Updated Dependencies**: Run `pip install nvidia-ml-py>=12.535.0` to remove deprecation warning
2. **Access Dashboard**: Open http://localhost:5000 in browser
3. **Test Job Submission**: Use CLI or API to submit test jobs
4. **Production Deployment**: On GPU server, the system will automatically detect and use available GPUs

---

## Notes

- All fixes maintain backward compatibility with existing API
- Database migrations not required (new tables will be created on first run)
- System gracefully handles absence of GPUs for development/testing
- Configuration uses sensible defaults when values not provided

---

**Status**: ✅ All Critical Issues Resolved  
**Server Status**: ✅ Running Successfully
