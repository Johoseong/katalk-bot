#!/usr/bin/env bash
# Build script for Render deployment

set -e  # Exit on error

echo "Starting build process..."

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Clone and setup MCP server
echo "Setting up Kakao MCP server..."
if [ ! -d "kakao-bot-mcp-server" ]; then
    echo "Cloning kakao-bot-mcp-server..."
    git clone https://github.com/inspirit941/kakao-bot-mcp-server.git
else
    echo "MCP server directory already exists, skipping clone..."
fi

# Install uv package manager for MCP server
echo "Installing uv package manager..."
pip install uv

# Install MCP server dependencies
echo "Installing MCP server dependencies..."
cd kakao-bot-mcp-server
uv sync || pip install -e .
cd ..

echo "Build completed successfully!"
