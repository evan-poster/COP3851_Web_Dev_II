#!/bin/bash

# Backend launch script for dev mode
# Run from backend directory

set -e  # Exit on error

echo "Starting backend setup and launch..."

# Sync dependencies
echo "Syncing uv dependencies..."
uv sync

# Run migrations (assume .env is configured)
echo "Running migrations..."
aerich init-db --force  # Init if not done
aerich migrate

# Start server
echo "Starting FastAPI server on http://localhost:8000"
echo "Access docs at http://localhost:8000/docs"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000