"""Checkpoint handler for ML frameworks."""
import os
import json
import shutil
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime


class CheckpointHandler:
    """Handle job checkpointing for PyTorch and TensorFlow."""
    
    def __init__(self, checkpoint_dir: str = "checkpoints"):
        """Initialize checkpoint handler.
        
        Args:
            checkpoint_dir: Directory for checkpoints
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def create_checkpoint_path(self, job_id: str) -> str:
        """Create checkpoint path for job.
        
        Args:
            job_id: Job ID
            
        Returns:
            Checkpoint path
        """
        job_dir = self.checkpoint_dir / job_id
        job_dir.mkdir(parents=True, exist_ok=True)
        return str(job_dir)
    
    def save_checkpoint_metadata(
        self,
        job_id: str,
        metadata: Dict[str, Any],
    ) -> None:
        """Save checkpoint metadata.
        
        Args:
            job_id: Job ID
            metadata: Checkpoint metadata
        """
        checkpoint_path = Path(self.create_checkpoint_path(job_id))
        metadata_file = checkpoint_path / "checkpoint_metadata.json"
        
        metadata['timestamp'] = datetime.now().isoformat()
        metadata['job_id'] = job_id
        
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def load_checkpoint_metadata(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Load checkpoint metadata.
        
        Args:
            job_id: Job ID
            
        Returns:
            Checkpoint metadata or None
        """
        checkpoint_path = Path(self.create_checkpoint_path(job_id))
        metadata_file = checkpoint_path / "checkpoint_metadata.json"
        
        if not metadata_file.exists():
            return None
        
        with open(metadata_file, 'r') as f:
            return json.load(f)
    
    def has_checkpoint(self, job_id: str) -> bool:
        """Check if job has checkpoint.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if checkpoint exists
        """
        checkpoint_path = Path(self.create_checkpoint_path(job_id))
        metadata_file = checkpoint_path / "checkpoint_metadata.json"
        return metadata_file.exists()
    
    def delete_checkpoint(self, job_id: str) -> bool:
        """Delete checkpoint for job.
        
        Args:
            job_id: Job ID
            
        Returns:
            True if deleted successfully
        """
        checkpoint_path = Path(self.create_checkpoint_path(job_id))
        
        if checkpoint_path.exists():
            try:
                shutil.rmtree(checkpoint_path)
                return True
            except Exception as e:
                print(f"Error deleting checkpoint: {e}")
                return False
        
        return False
    
    def list_checkpoints(self) -> list:
        """List all checkpoints.
        
        Returns:
            List of job IDs with checkpoints
        """
        if not self.checkpoint_dir.exists():
            return []
        
        job_ids = []
        for item in self.checkpoint_dir.iterdir():
            if item.is_dir():
                metadata_file = item / "checkpoint_metadata.json"
                if metadata_file.exists():
                    job_ids.append(item.name)
        
        return job_ids
    
    def get_checkpoint_size(self, job_id: str) -> int:
        """Get checkpoint size in bytes.
        
        Args:
            job_id: Job ID
            
        Returns:
            Size in bytes
        """
        checkpoint_path = Path(self.create_checkpoint_path(job_id))
        
        if not checkpoint_path.exists():
            return 0
        
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(checkpoint_path):
            for filename in filenames:
                filepath = Path(dirpath) / filename
                total_size += filepath.stat().st_size
        
        return total_size
    
    def cleanup_old_checkpoints(self, max_age_days: int = 7) -> int:
        """Remove old checkpoints.
        
        Args:
            max_age_days: Maximum age in days
            
        Returns:
            Number of deleted checkpoints
        """
        if not self.checkpoint_dir.exists():
            return 0
        
        deleted_count = 0
        current_time = datetime.now()
        
        for item in self.checkpoint_dir.iterdir():
            if item.is_dir():
                metadata_file = item / "checkpoint_metadata.json"
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r') as f:
                            metadata = json.load(f)
                        
                        timestamp = datetime.fromisoformat(metadata['timestamp'])
                        age = (current_time - timestamp).days
                        
                        if age > max_age_days:
                            shutil.rmtree(item)
                            deleted_count += 1
                    except Exception as e:
                        print(f"Error processing checkpoint {item.name}: {e}")
        
        return deleted_count
    
    def generate_pytorch_checkpoint_code(self, checkpoint_path: str) -> str:
        """Generate PyTorch checkpoint code.
        
        Args:
            checkpoint_path: Path to save checkpoint
            
        Returns:
            Python code for checkpointing
        """
        return f"""
# PyTorch Checkpoint Code
import torch
import os

def save_checkpoint(model, optimizer, epoch, loss, checkpoint_path='{checkpoint_path}'):
    '''Save model checkpoint.'''
    os.makedirs(checkpoint_path, exist_ok=True)
    checkpoint_file = os.path.join(checkpoint_path, 'checkpoint.pt')
    
    torch.save({{
        'epoch': epoch,
        'model_state_dict': model.state_dict(),
        'optimizer_state_dict': optimizer.state_dict(),
        'loss': loss,
    }}, checkpoint_file)
    
    print(f'Checkpoint saved: {{checkpoint_file}}')

def load_checkpoint(model, optimizer, checkpoint_path='{checkpoint_path}'):
    '''Load model checkpoint.'''
    checkpoint_file = os.path.join(checkpoint_path, 'checkpoint.pt')
    
    if os.path.exists(checkpoint_file):
        checkpoint = torch.load(checkpoint_file)
        model.load_state_dict(checkpoint['model_state_dict'])
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        epoch = checkpoint['epoch']
        loss = checkpoint['loss']
        
        print(f'Checkpoint loaded: {{checkpoint_file}}')
        return epoch, loss
    
    return 0, None
"""
    
    def generate_tensorflow_checkpoint_code(self, checkpoint_path: str) -> str:
        """Generate TensorFlow checkpoint code.
        
        Args:
            checkpoint_path: Path to save checkpoint
            
        Returns:
            Python code for checkpointing
        """
        return f"""
# TensorFlow Checkpoint Code
import tensorflow as tf
import os

def save_checkpoint(model, optimizer, epoch, checkpoint_path='{checkpoint_path}'):
    '''Save model checkpoint.'''
    os.makedirs(checkpoint_path, exist_ok=True)
    checkpoint_file = os.path.join(checkpoint_path, 'checkpoint')
    
    checkpoint = tf.train.Checkpoint(
        model=model,
        optimizer=optimizer,
        epoch=tf.Variable(epoch)
    )
    
    checkpoint.save(checkpoint_file)
    print(f'Checkpoint saved: {{checkpoint_file}}')

def load_checkpoint(model, optimizer, checkpoint_path='{checkpoint_path}'):
    '''Load model checkpoint.'''
    checkpoint_file = os.path.join(checkpoint_path, 'checkpoint')
    
    checkpoint = tf.train.Checkpoint(
        model=model,
        optimizer=optimizer,
        epoch=tf.Variable(0)
    )
    
    status = checkpoint.restore(tf.train.latest_checkpoint(checkpoint_path))
    
    if tf.train.latest_checkpoint(checkpoint_path):
        print(f'Checkpoint loaded: {{checkpoint_file}}')
        return int(checkpoint.epoch.numpy())
    
    return 0
"""
