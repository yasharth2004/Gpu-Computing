#!/bin/bash

echo "🚀 GPU/CPU Scheduler Visualizer - Setup Script"
echo "=============================================="
echo ""

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "❌ Homebrew is not installed. Installing Homebrew first..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
else
    echo "✅ Homebrew is already installed"
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "📦 Installing Node.js via Homebrew..."
    brew install node
else
    echo "✅ Node.js is already installed ($(node -v))"
fi

# Check if npm is available
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not available. Please install Node.js manually."
    exit 1
else
    echo "✅ npm is available ($(npm -v))"
fi

echo ""
echo "📦 Installing project dependencies..."
npm install

if [ $? -eq 0 ]; then
    echo ""
    echo "✨ Setup completed successfully!"
    echo ""
    echo "🎯 To start the development server, run:"
    echo "   npm run dev"
    echo ""
    echo "📖 The app will open automatically at http://localhost:3000"
else
    echo ""
    echo "❌ Installation failed. Please check the error messages above."
    exit 1
fi
