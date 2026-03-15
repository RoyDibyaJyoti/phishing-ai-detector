#!/bin/bash
echo "🚀 Starting AI Phishing Detection API..."
echo "📡 API will be available at: http://127.0.0.1:8000"
echo "📚 Docs: http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "--------------------------------"

# Activate venv if not already active
if [ -z "$VIRTUAL_ENV" ]; then
    source venv/bin/activate
fi

# Start FastAPI server
uvicorn ai_service.main:app --reload --host 127.0.0.1 --port 8000
