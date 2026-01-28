# Nutrition Tracker MCP Server

A Model Context Protocol server for daily macro tracking with protein density calculations, running totals, and deficit monitoring.

## Features

- **Smart Food Logging**: Log meals with full macro breakdown
- **Protein Density Calculation**: Automatically rates foods by protein per 100 calories
- **Running Totals**: See cumulative daily progress after each entry
- **Quick Database**: Pre-loaded with common high-protein foods
- **Custom Targets**: Set personalized calorie, protein, and fiber goals
- **Deficit Tracking**: Monitor daily caloric deficit based on TDEE

## Installation

```bash
pip install nutrition-tracker-mcp
```

Or with UV:
```bash
uv pip install nutrition-tracker-mcp
```

## Quick Start

### Claude Code Configuration

Add to `~/.claude.json`:

```json
{
  "mcpServers": {
    "nutrition-tracker": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "nutrition_tracker_mcp.server"]
    }
  }
}
```

## Tools

### `log_food`
Log a food item with full macros.

```
log_food(
  name="Grilled Chicken Breast",
  calories=165,
  protein=31,
  carbs=0,
  fiber=0,
  fat=3.6,
  portion="100g"
)
```

### `log_quick_food`
Quick log from the built-in database.

```
log_quick_food(food_key="fairlife_shake", multiplier=1.0)
```

Available foods:
- `fairlife_shake` - 150 cal, 30g protein
- `good_culture_cottage` - 180 cal, 28g protein
- `quest_chips` - 140 cal, 18g protein
- `ole_extreme_wellness` - 60 cal, 5g protein
- `chicken_breast` - 165 cal, 31g protein
- `egg_whole` - 70 cal, 6g protein
- `egg_white` - 17 cal, 4g protein
- `greek_yogurt_nonfat` - 100 cal, 17g protein

### `get_daily_summary`
Get complete daily report with all entries.

### `calculate_protein_density`
Calculate protein density for any food.

### `get_remaining_budget`
See calories and macros remaining for the day with suggestions.

### `set_targets`
Customize daily targets:
```
set_targets(calories=1500, protein=120, fiber=30, tdee=2200)
```

### `add_custom_food`
Add your own foods to the quick-log database.

### `undo_last_entry`
Remove the most recent food log.

## Protein Density Ratings

| Rating | Density | Examples |
|--------|---------|----------|
| Excellent | >15g/100cal | Chicken breast, egg whites, Fairlife |
| Good | 10-15g/100cal | Whole eggs, cottage cheese, Quest chips |
| Moderate | 5-10g/100cal | Greek yogurt, lean ground turkey |
| Low | <5g/100cal | Most carbs, oils, sauces |

## Default Targets

- Calories: 1,250/day
- Protein: 100g/day
- Fiber: 25g/day
- TDEE: 2,000 calories

## License

MIT
