#!/bin/bash

# Social Signal Loop Startup Script for AIFlow.to
# Phase IV: Social Signal Loop Automation

echo "🚀 Starting AIFlow.to Social Signal Loop - Phase IV"
echo "=================================================="

# Set environment variables
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
export LOG_LEVEL="INFO"
export ENVIRONMENT="production"

# Check if required directories exist
echo "📁 Checking directory structure..."
required_dirs=("automation" "orchestrator" "config" "logs")

for dir in "${required_dirs[@]}"; do
    if [ ! -d "$dir" ]; then
        echo "Creating directory: $dir"
        mkdir -p "$dir"
    fi
done

# Check if config files exist
echo "⚙️ Checking configuration files..."
config_files=(
    "config/brand-voice-persona.json"
    "config/trend-config.json"
    "config/content-config.json"
    "config/amplification-config.json"
    "config/orchestrator-config.json"
)

for config in "${config_files[@]}"; do
    if [ ! -f "$config" ]; then
        echo "⚠️ Warning: Config file $config not found"
    fi
done

# Check Python dependencies
echo "🐍 Checking Python dependencies..."
if ! python -c "import aiohttp, asyncio, json, logging" 2>/dev/null; then
    echo "Installing required Python packages..."
    pip install aiohttp asyncio python-dotenv openai
fi

# Create logs directory if it doesn't exist
mkdir -p logs

# Start the Social Signal Loop Orchestrator
echo "🎯 Starting Social Signal Loop Orchestrator..."
echo "Logs will be saved to logs/social_signal_loop.log"

# Run the orchestrator in the background
nohup python orchestrator/social-signal-loop-orchestrator.py > logs/orchestrator.log 2>&1 &

ORCHESTRATOR_PID=$!
echo "Orchestrator started with PID: $ORCHESTRATOR_PID"

# Save PID for monitoring
echo $ORCHESTRATOR_PID > logs/orchestrator.pid

# Wait a moment and check if it's running
sleep 3
if ps -p $ORCHESTRATOR_PID > /dev/null; then
    echo "✅ Social Signal Loop is running successfully!"
    echo ""
    echo "📊 Monitoring Commands:"
    echo "  View logs: tail -f logs/social_signal_loop.log"
    echo "  View orchestrator logs: tail -f logs/orchestrator.log"
    echo "  Check status: python scripts/check-status.py"
    echo "  Stop loop: ./scripts/stop-social-signal-loop.sh"
    echo ""
    echo "🔗 Social Media Platforms Monitoring:"
    echo "  TikTok: Real-time trend detection activated"
    echo "  Twitter/X: Trending topics monitoring active"
    echo "  LinkedIn: Professional engagement enabled"
    echo ""
    echo "⏱️ Response Time Targets:"
    echo "  Immediate response: <30 minutes"
    echo "  High priority: <60 minutes"
    echo "  Medium priority: <3 hours"
    echo "  Low priority: <24 hours"
else
    echo "❌ Failed to start Social Signal Loop"
    echo "Check logs/orchestrator.log for errors"
    exit 1
fi

echo ""
echo "🎉 Phase IV: Social Signal Loop is now operational!"
echo "Automated social media engagement and trend response active."