#!/bin/bash

# Nova Compiler Setup and Run Script for Mac/Linux
echo "Setting up Nova Compiler..."

# Check if python3 is installed
if ! command -v python3 &> /dev/null
then
    echo "Error: python3 could not be found. Please install Python 3."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the app
echo "Starting Nova Web Dashboard..."
echo "Please open http://127.0.0.1:5001 in your browser if it doesn't open automatically."
python3 app.py
