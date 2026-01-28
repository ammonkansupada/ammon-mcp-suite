#!/usr/bin/env python3
"""Generate Claude Code MCP configuration for Ammon MCP Suite."""

import json
import os
from pathlib import Path

SUITE_DIR = Path(__file__).parent.absolute()

def generate_config():
    """Generate MCP server configuration."""

    config = {
        "nutrition-tracker": {
            "type": "stdio",
            "command": "/opt/homebrew/bin/uv",
            "args": [
                "run",
                "--with", "mcp[cli]",
                "--with-editable", str(SUITE_DIR / "nutrition-tracker"),
                "mcp", "run",
                str(SUITE_DIR / "nutrition-tracker/src/nutrition_tracker_mcp/server.py")
            ],
            "env": {}
        },
        "meal-prep": {
            "type": "stdio",
            "command": "/opt/homebrew/bin/uv",
            "args": [
                "run",
                "--with", "mcp[cli]",
                "--with-editable", str(SUITE_DIR / "meal-prep"),
                "mcp", "run",
                str(SUITE_DIR / "meal-prep/src/meal_prep_mcp/server.py")
            ],
            "env": {}
        },
        "restaurant-guide": {
            "type": "stdio",
            "command": "/opt/homebrew/bin/uv",
            "args": [
                "run",
                "--with", "mcp[cli]",
                "--with-editable", str(SUITE_DIR / "restaurant-guide"),
                "mcp", "run",
                str(SUITE_DIR / "restaurant-guide/src/restaurant_guide_mcp/server.py")
            ],
            "env": {}
        },
        "document-creator": {
            "type": "stdio",
            "command": "/opt/homebrew/bin/uv",
            "args": [
                "run",
                "--with", "mcp[cli]",
                "--with", "python-docx",
                "--with-editable", str(SUITE_DIR / "document-creator"),
                "mcp", "run",
                str(SUITE_DIR / "document-creator/src/document_creator_mcp/server.py")
            ],
            "env": {}
        }
    }

    print("Add this to your ~/.claude.json under mcpServers:\n")
    print(json.dumps(config, indent=2))

    # Also save to file
    config_file = SUITE_DIR / "claude_config.json"
    with open(config_file, 'w') as f:
        json.dumps(config, indent=2, file=f)
    print(f"\n\nConfig saved to: {config_file}")

if __name__ == "__main__":
    generate_config()
