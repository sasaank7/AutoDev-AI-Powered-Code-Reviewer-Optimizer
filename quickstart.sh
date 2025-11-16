#!/bin/bash

# AutoDev Quick Start Script
# This script sets up and runs AutoDev quickly

set -e

echo "🚀 AutoDev Quick Start"
echo "======================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.10"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $REQUIRED_VERSION or higher is required (found $PYTHON_VERSION)"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
echo "✅ Dependencies installed"
echo ""

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found"
    echo "📝 Creating .env from .env.example..."
    cp .env.example .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys!"
    echo "   - OPENAI_API_KEY (required)"
    echo "   - ANTHROPIC_API_KEY (optional)"
    echo "   - GITHUB_TOKEN (optional)"
    echo ""
    read -p "Press Enter after you've configured your .env file..."
else
    echo "✅ .env file found"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Choose how to run AutoDev:"
echo "  1) Backend API only"
echo "  2) Frontend UI only"
echo "  3) Both (recommended)"
echo ""
read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        echo "🚀 Starting backend..."
        cd autodev && python -m backend.main
        ;;
    2)
        echo "🚀 Starting frontend..."
        cd autodev && streamlit run frontend/app.py
        ;;
    3)
        echo "🚀 Starting both backend and frontend..."
        echo "📡 Backend will run on: http://localhost:8000"
        echo "🎨 Frontend will run on: http://localhost:8501"
        echo ""

        # Start backend in background
        cd autodev
        python -m backend.main &
        BACKEND_PID=$!

        # Wait a bit for backend to start
        sleep 3

        # Start frontend
        streamlit run frontend/app.py

        # Kill backend when frontend exits
        kill $BACKEND_PID
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac
