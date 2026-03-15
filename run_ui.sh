#!/bin/bash
echo "🎨 Starting Phishing Detector UI..."
echo "🌐 Open in browser: http://localhost:8501"
echo ""

# Activate venv
if [ -z "$VIRTUAL_ENV" ]; then
    source venv/bin/activate
fi

# Start Streamlit
streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
