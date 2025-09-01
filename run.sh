#!/usr/bin/env bash
set -e

echo "📦 Installing Python dependencies..."
source venv/bin/activate
pip install -r requirements.txt

echo "📦 Installing Go dependencies..."
cd cmd
go get nhooyr.io/websocket
go mod tidy
cd ..

echo "🚀 Starting Python backend..."
python -m local_agent.api.server &

echo "🎨 Starting Go Bubble Tea TUI..."
cd cmd
go run ./chat_ui.go

