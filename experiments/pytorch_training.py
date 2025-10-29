"""Example PyTorch training job for testing GPU scheduler."""
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import time
import os
import argparse


class SimpleModel(nn.Module):
    """Simple neural network for testing."""
    
    def __init__(self, input_size=784, hidden_size=256, num_classes=10):
        super(SimpleModel, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, hidden_size)
        self.fc3 = nn.Linear(hidden_size, num_classes)
    
    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.fc2(x)
        x = self.relu(x)
        x = self.fc3(x)
        return x


def train_epoch(model, dataloader, criterion, optimizer, device):
    """Train for one epoch."""
    model.train()
    total_loss = 0
    
    for batch_idx, (data, target) in enumerate(dataloader):
        data, target = data.to(device), target.to(device)
        
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()
        
        total_loss += loss.item()
    
    return total_loss / len(dataloader)


def main():
    parser = argparse.ArgumentParser(description='PyTorch Training Example')
    parser.add_argument('--epochs', type=int, default=3, help='Number of epochs (default: 3 for demo)')
    parser.add_argument('--batch-size', type=int, default=64, help='Batch size')
    parser.add_argument('--lr', type=float, default=0.001, help='Learning rate')
    parser.add_argument('--checkpoint-interval', type=int, default=5, help='Checkpoint interval')
    args = parser.parse_args()
    
    # Check for GPU
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"CUDA_VISIBLE_DEVICES: {os.environ.get('CUDA_VISIBLE_DEVICES', 'Not set')}")
    
    # Create dummy dataset
    print("Creating dataset...")
    X = torch.randn(1000, 784)
    y = torch.randint(0, 10, (1000,))
    dataset = TensorDataset(X, y)
    dataloader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)
    
    # Create model
    print("Creating model...")
    model = SimpleModel().to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr)
    
    # Check for checkpoint
    checkpoint_path = os.environ.get('CHECKPOINT_PATH')
    start_epoch = 0
    
    if checkpoint_path and os.path.exists(os.path.join(checkpoint_path, 'checkpoint.pt')):
        print(f"Loading checkpoint from {checkpoint_path}")
        checkpoint = torch.load(os.path.join(checkpoint_path, 'checkpoint.pt'))
        model.load_state_dict(checkpoint['model_state_dict'])
        optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
        start_epoch = checkpoint['epoch'] + 1
        print(f"Resuming from epoch {start_epoch}")
    
    # Training loop
    print(f"Training for {args.epochs} epochs...")
    for epoch in range(start_epoch, args.epochs):
        epoch_start = time.time()
        
        loss = train_epoch(model, dataloader, criterion, optimizer, device)
        
        epoch_time = time.time() - epoch_start
        
        print(f"Epoch {epoch+1}/{args.epochs} - Loss: {loss:.4f} - Time: {epoch_time:.2f}s")
        
        # Save checkpoint
        if checkpoint_path and (epoch + 1) % args.checkpoint_interval == 0:
            os.makedirs(checkpoint_path, exist_ok=True)
            checkpoint_file = os.path.join(checkpoint_path, 'checkpoint.pt')
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'optimizer_state_dict': optimizer.state_dict(),
                'loss': loss,
            }, checkpoint_file)
            print(f"Checkpoint saved: {checkpoint_file}")
    
    print("Training completed!")


if __name__ == '__main__':
    main()
