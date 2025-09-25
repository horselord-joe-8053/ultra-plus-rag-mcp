#!/usr/bin/env python3
"""
Run the Generic RAG MCP server (profile-aware).
"""

import sys
from pathlib import Path

# Add project root to Python path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config.langchain_settings import load_langchain_config
from servers.generic_mcp_server import run_http

if __name__ == "__main__":
    config = load_langchain_config()
    print(f"Starting Generic RAG MCP server on port {config.mcp_port}")
    print(f"MCP server will be available at: http://localhost:{config.mcp_port}/mcp")
    
    run_http()
