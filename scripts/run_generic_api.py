#!/usr/bin/env python3
"""
Run the Generic RAG API server (profile-aware).
"""

import sys
import uvicorn
from pathlib import Path

# Add project root to Python path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.langchain_settings import load_langchain_config
from api.generic_fastapi_app import app

if __name__ == "__main__":
    config = load_langchain_config()
    print(f"Starting Generic RAG API server on port {config.api_port}")
    print(f"API documentation available at: http://localhost:{config.api_port}/docs")
    print(f"Health check available at: http://localhost:{config.api_port}/health")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=config.api_port,
        log_level="info",
        reload=False  # Set to True for development
    )
