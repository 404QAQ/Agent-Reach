#!/usr/bin/env python3
"""Standalone MCP stdio launcher for mcporter."""

import sys
import os

# Ensure we can find browser_agent package
tool_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, tool_dir)

from mcp_server import run

run()
