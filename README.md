# Ammon MCP Suite

A collection of Model Context Protocol (MCP) servers for personal productivity, nutrition tracking, and document creation.

## Included Servers

### 1. Nutrition Tracker MCP
Track daily macros with protein density calculations and running totals.

**Tools:**
- `log_food` - Log food with full macros
- `log_quick_food` - Quick log from built-in database
- `get_daily_summary` - Complete daily report
- `calculate_protein_density` - Calculate protein per 100 calories
- `get_remaining_budget` - See what's left to eat
- `set_targets` - Customize calorie/protein goals

### 2. Meal Prep MCP
Recipe research, modification, and batch cooking calculations.

**Tools:**
- `calculate_recipe_macros` - Calculate batch and per-serving macros
- `suggest_ingredient_swaps` - Get healthier, higher-protein alternatives
- `get_recipe` - Get saved recipes with full details
- `plan_weekly_prep` - Generate weekly meal prep plan
- `scale_recipe` - Scale recipes to different servings

### 3. Restaurant Guide MCP
Find macro-friendly options when dining out.

**Tools:**
- `get_restaurant_recommendations` - Get options by cuisine type
- `analyze_menu_item` - Estimate macros for any dish
- `plan_dinner_day` - Plan eating around dinner out
- `log_restaurant_visit` - Save restaurants for future reference
- `calculate_alcohol_calories` - Track drinks

### 4. Document Creator MCP
Generate professional business documents.

**Tools:**
- `list_document_types` - See available templates
- `get_document_template` - Get structure for any document type
- `generate_executive_brief` - Create one-page decision doc
- `generate_meeting_prep` - Create meeting prep document
- `generate_loi_structure` - Create Letter of Intent structure
- `check_writing_quality` - Check for style issues

## Installation

### Quick Install (All Servers)

```bash
cd /Users/ammonkansupada/mcp-servers/ammon-mcp-suite
pip install -e ./nutrition-tracker
pip install -e ./meal-prep
pip install -e ./restaurant-guide
pip install -e ./document-creator
```

### Claude Code Configuration

Add to your `~/.claude.json` under the project's `mcpServers`:

```json
{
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
```

### Using with UV (Recommended)

```json
{
  "nutrition-tracker": {
    "type": "stdio",
    "command": "/opt/homebrew/bin/uv",
    "args": [
      "run",
      "--with", "mcp[cli]",
      "--with-editable", "/Users/ammonkansupada/mcp-servers/ammon-mcp-suite/nutrition-tracker",
      "mcp", "run",
      "/Users/ammonkansupada/mcp-servers/ammon-mcp-suite/nutrition-tracker/src/nutrition_tracker_mcp/server.py"
    ],
    "env": {}
  }
}
```

## Usage Examples

### Nutrition Tracking

```
> Log my breakfast: 2 eggs and a Fairlife shake

Logged:
- 2 whole eggs: 140 cal, 12g protein (8.6g/100cal)
- Fairlife shake: 150 cal, 30g protein (20.0g/100cal)

Daily Total: 290 cal, 42g protein
Remaining: 960 cal, 58g protein to target
```

### Meal Prep

```
> What swaps can make my Alfredo sauce healthier?

Suggested Swaps:
- Heavy cream → Greek yogurt: -720 cal, +12g protein
- Cream cheese → Cottage cheese: -620 cal, +14g protein

Total potential: -1,340 calories, +26g protein
```

### Restaurant Guide

```
> Going to an Italian restaurant tonight

Top Picks for Italian:
1. Grilled Chicken with Vegetables - 450 cal, 42g protein (best choice)
2. Chicken Parmigiana - 650 cal, 45g protein
3. Chicken Piccata - 550 cal, 40g protein

Modifications to request:
- Sauce on the side
- Light on the oil/butter
```

## Monetization

These servers are designed to be published on MCP marketplaces:

- **MCPize** (https://mcpize.com/) - 70% revenue share
- **MCP Registry** (https://registry.modelcontextprotocol.io/)

### Pricing Strategy

| Server | Price Model | Suggested Price |
|--------|-------------|-----------------|
| Nutrition Tracker | Subscription | $4.99/month |
| Meal Prep | Subscription | $4.99/month |
| Restaurant Guide | Subscription | $2.99/month |
| Document Creator | Per-use | $0.10/document |
| **Bundle** | Subscription | $9.99/month |

## Development

Each server is a standalone Python package. To develop:

```bash
cd nutrition-tracker
pip install -e ".[dev]"
python -m nutrition_tracker_mcp.server
```

## License

MIT License - See individual packages for details.

## Author

Ammon Kansupada
