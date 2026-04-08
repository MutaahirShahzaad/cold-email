#!/bin/bash
# start.sh - Glitch startup script for Cold Email Agent

# Install Python dependencies
pip install -r requirements.txt

# Create uploads directory if not exists
mkdir -p uploads

# Start the FastAPI server with uvicorn
# Using PORT environment variable that Glitch provides
python -m uvicorn app:app --host 0.0.0.0 --port ${PORT:-3000}