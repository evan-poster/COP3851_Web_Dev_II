#!/bin/bash

# Frontend launch script for dev mode
# Run from frontend directory

set -e  # Exit on error

echo "Starting frontend setup and launch..."

# Install dependencies
echo "Installing bun dependencies..."
bun install

# Start dev server
echo "Starting frontend dev server on http://localhost:3000"
bun run dev