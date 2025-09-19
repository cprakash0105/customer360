#!/usr/bin/env python3
"""
Local runner for Customer 360 POC without Docker
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.main import app
import uvicorn

if __name__ == "__main__":
    print("Starting Customer 360 POC API locally...")
    print("API will be available at: http://127.0.0.1:8000")
    print("API docs at: http://127.0.0.1:8000/docs")
    
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )