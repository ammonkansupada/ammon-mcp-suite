#!/bin/bash

# Ammon MCP Suite - Installation Script

echo "🚀 Installing Ammon MCP Suite..."

SUITE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Install each server in editable mode
echo "📦 Installing Nutrition Tracker..."
pip install -e "$SUITE_DIR/nutrition-tracker"

echo "📦 Installing Meal Prep..."
pip install -e "$SUITE_DIR/meal-prep"

echo "📦 Installing Restaurant Guide..."
pip install -e "$SUITE_DIR/restaurant-guide"

echo "📦 Installing Document Creator..."
pip install -e "$SUITE_DIR/document-creator"

echo ""
echo "✅ Installation complete!"
echo ""
echo "Add these to your Claude Code config (~/.claude.json):"
echo ""
cat << 'EOF'
{
  "mcpServers": {
    "nutrition-tracker": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "nutrition_tracker_mcp.server"],
      "env": {}
    },
    "meal-prep": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "meal_prep_mcp.server"],
      "env": {}
    },
    "restaurant-guide": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "restaurant_guide_mcp.server"],
      "env": {}
    },
    "document-creator": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "document_creator_mcp.server"],
      "env": {}
    }
  }
}
EOF

echo ""
echo "Or run: python $SUITE_DIR/generate_config.py"
