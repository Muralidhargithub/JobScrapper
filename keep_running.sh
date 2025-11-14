#!/bin/bash
# Keep API running forever - auto-restarts if it crashes

cd "/Users/vn58tn0/Downloads/MCP learn"

while true; do
    echo "$(date): Starting API server..."
    python3 api.py
    
    echo "$(date): API stopped. Restarting in 5 seconds..."
    sleep 5
done

