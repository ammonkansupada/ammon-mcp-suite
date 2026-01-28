"""Nutrition Tracker MCP Server - Main server implementation."""

import json
import logging
from datetime import datetime, date
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("Nutrition Tracker MCP Server")

# In-memory storage (can be persisted to file)
@dataclass
class FoodEntry:
    name: str
    portion: str
    calories: float
    protein: float
    carbs: float
    fiber: float
    fat: float
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def net_carbs(self) -> float:
        return max(0, self.carbs - self.fiber)

    @property
    def protein_density(self) -> float:
        """Protein per 100 calories."""
        if self.calories == 0:
            return 0
        return (self.protein / self.calories) * 100

@dataclass
class DailyLog:
    date: str
    entries: List[FoodEntry] = field(default_factory=list)

    @property
    def total_calories(self) -> float:
        return sum(e.calories for e in self.entries)

    @property
    def total_protein(self) -> float:
        return sum(e.protein for e in self.entries)

    @property
    def total_carbs(self) -> float:
        return sum(e.carbs for e in self.entries)

    @property
    def total_fiber(self) -> float:
        return sum(e.fiber for e in self.entries)

    @property
    def total_fat(self) -> float:
        return sum(e.fat for e in self.entries)

    @property
    def total_net_carbs(self) -> float:
        return sum(e.net_carbs for e in self.entries)

    @property
    def overall_protein_density(self) -> float:
        if self.total_calories == 0:
            return 0
        return (self.total_protein / self.total_calories) * 100

# Storage
daily_logs: Dict[str, DailyLog] = {}

# Default targets (customizable)
DEFAULT_TARGETS = {
    "calories": 1250,
    "protein": 100,
    "fiber": 25,
    "tdee": 2000
}

# Common foods database
FOODS_DATABASE = {
    "fairlife_shake": {"name": "Fairlife Protein Shake", "portion": "1 bottle", "calories": 150, "protein": 30, "carbs": 3, "fiber": 0, "fat": 2.5},
    "good_culture_cottage": {"name": "Good Culture 2% Cottage Cheese", "portion": "1 cup (227g)", "calories": 180, "protein": 28, "carbs": 6, "fiber": 0, "fat": 5},
    "quest_chips": {"name": "Quest Protein Chips", "portion": "1 bag", "calories": 140, "protein": 18, "carbs": 5, "fiber": 1, "fat": 5},
    "ole_extreme_wellness": {"name": "Ole Extreme Wellness Wrap", "portion": "1 wrap", "calories": 60, "protein": 5, "carbs": 11, "fiber": 6, "fat": 2},
    "ole_zero_carb": {"name": "Ole Zero Net Carb Wrap", "portion": "1 wrap", "calories": 45, "protein": 5, "carbs": 9, "fiber": 9, "fat": 1.5},
    "kachava": {"name": "Ka'Chava Shake", "portion": "1 scoop", "calories": 240, "protein": 25, "carbs": 24, "fiber": 9, "fat": 7},
    "egg_whole": {"name": "Whole Egg", "portion": "1 large", "calories": 70, "protein": 6, "carbs": 0.5, "fiber": 0, "fat": 5},
    "egg_white": {"name": "Egg White", "portion": "1 large", "calories": 17, "protein": 4, "carbs": 0.2, "fiber": 0, "fat": 0},
    "chicken_breast": {"name": "Chicken Breast (grilled)", "portion": "100g", "calories": 165, "protein": 31, "carbs": 0, "fiber": 0, "fat": 3.6},
    "greek_yogurt_nonfat": {"name": "Greek Yogurt (nonfat)", "portion": "1 cup", "calories": 100, "protein": 17, "carbs": 6, "fiber": 0, "fat": 0.7},
}

def get_today() -> str:
    return date.today().isoformat()

def get_or_create_log(log_date: str = None) -> DailyLog:
    if log_date is None:
        log_date = get_today()
    if log_date not in daily_logs:
        daily_logs[log_date] = DailyLog(date=log_date)
    return daily_logs[log_date]

def format_protein_density_rating(density: float) -> str:
    if density >= 15:
        return f"{density:.1f}g/100cal (Excellent)"
    elif density >= 10:
        return f"{density:.1f}g/100cal (Good)"
    elif density >= 5:
        return f"{density:.1f}g/100cal (Moderate)"
    else:
        return f"{density:.1f}g/100cal (Low)"


@mcp.tool()
def log_food(
    name: str,
    calories: float,
    protein: float,
    carbs: float = 0,
    fiber: float = 0,
    fat: float = 0,
    portion: str = "1 serving",
    log_date: str = None
) -> str:
    """
    Log a food item with macros. Returns running daily totals.

    Args:
        name: Food name
        calories: Total calories
        protein: Protein in grams
        carbs: Total carbs in grams (default 0)
        fiber: Fiber in grams (default 0)
        fat: Fat in grams (default 0)
        portion: Portion description (default "1 serving")
        log_date: Date in YYYY-MM-DD format (default today)
    """
    daily_log = get_or_create_log(log_date)

    entry = FoodEntry(
        name=name,
        portion=portion,
        calories=calories,
        protein=protein,
        carbs=carbs,
        fiber=fiber,
        fat=fat
    )
    daily_log.entries.append(entry)

    targets = DEFAULT_TARGETS

    result = {
        "logged": {
            "name": name,
            "portion": portion,
            "calories": calories,
            "protein": f"{protein}g",
            "carbs": f"{carbs}g",
            "net_carbs": f"{entry.net_carbs}g",
            "fiber": f"{fiber}g",
            "fat": f"{fat}g",
            "protein_density": format_protein_density_rating(entry.protein_density)
        },
        "daily_totals": {
            "calories": {
                "current": daily_log.total_calories,
                "target": targets["calories"],
                "remaining": targets["calories"] - daily_log.total_calories,
                "percent": f"{(daily_log.total_calories / targets['calories']) * 100:.0f}%"
            },
            "protein": {
                "current": f"{daily_log.total_protein}g",
                "target": f"{targets['protein']}g",
                "remaining": f"{targets['protein'] - daily_log.total_protein}g",
                "percent": f"{(daily_log.total_protein / targets['protein']) * 100:.0f}%"
            },
            "fiber": {
                "current": f"{daily_log.total_fiber}g",
                "target": f"{targets['fiber']}g",
                "remaining": f"{targets['fiber'] - daily_log.total_fiber}g",
                "percent": f"{(daily_log.total_fiber / targets['fiber']) * 100:.0f}%"
            },
            "net_carbs": f"{daily_log.total_net_carbs}g",
            "overall_protein_density": format_protein_density_rating(daily_log.overall_protein_density)
        },
        "estimated_deficit": daily_log.total_calories - targets["tdee"]
    }

    return json.dumps(result, indent=2)


@mcp.tool()
def log_quick_food(food_key: str, multiplier: float = 1.0, log_date: str = None) -> str:
    """
    Log a food from the built-in database with optional portion multiplier.

    Args:
        food_key: Key from foods database (fairlife_shake, quest_chips, chicken_breast, etc.)
        multiplier: Portion multiplier (0.5 for half, 2 for double, etc.)
        log_date: Date in YYYY-MM-DD format (default today)

    Available foods: fairlife_shake, good_culture_cottage, quest_chips, ole_extreme_wellness,
                    ole_zero_carb, kachava, egg_whole, egg_white, chicken_breast, greek_yogurt_nonfat
    """
    if food_key not in FOODS_DATABASE:
        return json.dumps({"error": f"Food '{food_key}' not found. Available: {list(FOODS_DATABASE.keys())}"})

    food = FOODS_DATABASE[food_key]
    portion_desc = food["portion"] if multiplier == 1 else f"{multiplier}x {food['portion']}"

    return log_food(
        name=food["name"],
        calories=food["calories"] * multiplier,
        protein=food["protein"] * multiplier,
        carbs=food["carbs"] * multiplier,
        fiber=food["fiber"] * multiplier,
        fat=food["fat"] * multiplier,
        portion=portion_desc,
        log_date=log_date
    )


@mcp.tool()
def get_daily_summary(log_date: str = None) -> str:
    """
    Get complete daily summary with all entries and totals.

    Args:
        log_date: Date in YYYY-MM-DD format (default today)
    """
    if log_date is None:
        log_date = get_today()

    if log_date not in daily_logs:
        return json.dumps({"message": f"No entries logged for {log_date}"})

    daily_log = daily_logs[log_date]
    targets = DEFAULT_TARGETS

    entries = []
    for e in daily_log.entries:
        entries.append({
            "name": e.name,
            "portion": e.portion,
            "calories": e.calories,
            "protein": f"{e.protein}g",
            "carbs": f"{e.carbs}g",
            "net_carbs": f"{e.net_carbs}g",
            "fiber": f"{e.fiber}g",
            "fat": f"{e.fat}g",
            "protein_density": f"{e.protein_density:.1f}g/100cal"
        })

    summary = {
        "date": log_date,
        "entries": entries,
        "totals": {
            "calories": daily_log.total_calories,
            "protein": f"{daily_log.total_protein}g",
            "carbs": f"{daily_log.total_carbs}g",
            "net_carbs": f"{daily_log.total_net_carbs}g",
            "fiber": f"{daily_log.total_fiber}g",
            "fat": f"{daily_log.total_fat}g"
        },
        "vs_targets": {
            "calories": {
                "actual": daily_log.total_calories,
                "target": targets["calories"],
                "delta": daily_log.total_calories - targets["calories"]
            },
            "protein": {
                "actual": f"{daily_log.total_protein}g",
                "target": f"{targets['protein']}g",
                "delta": f"{daily_log.total_protein - targets['protein']:+.0f}g"
            },
            "fiber": {
                "actual": f"{daily_log.total_fiber}g",
                "target": f"{targets['fiber']}g",
                "delta": f"{daily_log.total_fiber - targets['fiber']:+.0f}g"
            }
        },
        "protein_density": format_protein_density_rating(daily_log.overall_protein_density),
        "estimated_deficit": f"{daily_log.total_calories - targets['tdee']} calories"
    }

    return json.dumps(summary, indent=2)


@mcp.tool()
def calculate_protein_density(calories: float, protein: float) -> str:
    """
    Calculate protein density for a food item.

    Args:
        calories: Total calories
        protein: Protein in grams

    Returns rating: Excellent (>15g), Good (10-15g), Moderate (5-10g), Low (<5g) per 100 calories
    """
    if calories == 0:
        return json.dumps({"error": "Calories cannot be zero"})

    density = (protein / calories) * 100

    return json.dumps({
        "protein_density": f"{density:.1f}g per 100 calories",
        "rating": format_protein_density_rating(density),
        "explanation": "Protein density = (Protein g / Calories) x 100"
    })


@mcp.tool()
def get_remaining_budget(log_date: str = None) -> str:
    """
    Get remaining calorie and macro budget for the day with suggestions.

    Args:
        log_date: Date in YYYY-MM-DD format (default today)
    """
    if log_date is None:
        log_date = get_today()

    daily_log = get_or_create_log(log_date)
    targets = DEFAULT_TARGETS

    cal_remaining = targets["calories"] - daily_log.total_calories
    protein_remaining = targets["protein"] - daily_log.total_protein
    fiber_remaining = targets["fiber"] - daily_log.total_fiber

    suggestions = []
    if protein_remaining > 20:
        suggestions.append(f"Fairlife shake (30g protein, 150 cal) to close protein gap")
    if protein_remaining > 0 and protein_remaining <= 20:
        suggestions.append(f"Quest chips (18g protein, 140 cal) for remaining protein")
    if fiber_remaining > 10:
        suggestions.append(f"Add vegetables or an Ole wrap (6g fiber) for fiber")

    return json.dumps({
        "remaining": {
            "calories": cal_remaining,
            "protein": f"{protein_remaining}g",
            "fiber": f"{fiber_remaining}g"
        },
        "suggestions": suggestions if suggestions else ["On track for targets!"],
        "can_eat": f"You have {cal_remaining} calories remaining. Aim for {protein_remaining}g more protein."
    }, indent=2)


@mcp.tool()
def list_foods_database() -> str:
    """List all foods in the quick-log database with their macros."""
    foods = []
    for key, food in FOODS_DATABASE.items():
        density = (food["protein"] / food["calories"]) * 100 if food["calories"] > 0 else 0
        foods.append({
            "key": key,
            "name": food["name"],
            "portion": food["portion"],
            "calories": food["calories"],
            "protein": f"{food['protein']}g",
            "protein_density": f"{density:.1f}g/100cal"
        })

    return json.dumps({"foods": foods}, indent=2)


@mcp.tool()
def add_custom_food(
    key: str,
    name: str,
    portion: str,
    calories: float,
    protein: float,
    carbs: float = 0,
    fiber: float = 0,
    fat: float = 0
) -> str:
    """
    Add a custom food to the database for quick logging later.

    Args:
        key: Unique key for quick reference (e.g., "my_enchilada_roll")
        name: Display name
        portion: Portion description
        calories: Calories per portion
        protein: Protein in grams
        carbs: Carbs in grams
        fiber: Fiber in grams
        fat: Fat in grams
    """
    FOODS_DATABASE[key] = {
        "name": name,
        "portion": portion,
        "calories": calories,
        "protein": protein,
        "carbs": carbs,
        "fiber": fiber,
        "fat": fat
    }

    density = (protein / calories) * 100 if calories > 0 else 0

    return json.dumps({
        "success": True,
        "message": f"Added '{name}' to database",
        "key": key,
        "protein_density": format_protein_density_rating(density)
    })


@mcp.tool()
def set_targets(
    calories: int = None,
    protein: int = None,
    fiber: int = None,
    tdee: int = None
) -> str:
    """
    Update daily macro targets.

    Args:
        calories: Daily calorie target
        protein: Daily protein target in grams
        fiber: Daily fiber target in grams
        tdee: Total daily energy expenditure (for deficit calculation)
    """
    global DEFAULT_TARGETS

    if calories is not None:
        DEFAULT_TARGETS["calories"] = calories
    if protein is not None:
        DEFAULT_TARGETS["protein"] = protein
    if fiber is not None:
        DEFAULT_TARGETS["fiber"] = fiber
    if tdee is not None:
        DEFAULT_TARGETS["tdee"] = tdee

    return json.dumps({
        "success": True,
        "current_targets": DEFAULT_TARGETS
    })


@mcp.tool()
def undo_last_entry(log_date: str = None) -> str:
    """
    Remove the last logged food entry.

    Args:
        log_date: Date in YYYY-MM-DD format (default today)
    """
    if log_date is None:
        log_date = get_today()

    if log_date not in daily_logs or not daily_logs[log_date].entries:
        return json.dumps({"error": "No entries to remove"})

    removed = daily_logs[log_date].entries.pop()

    return json.dumps({
        "success": True,
        "removed": {
            "name": removed.name,
            "calories": removed.calories,
            "protein": f"{removed.protein}g"
        },
        "entries_remaining": len(daily_logs[log_date].entries)
    })


def main():
    """Main entry point for the server."""
    logger.info("Starting Nutrition Tracker MCP Server...")
    mcp.run()


app = mcp

if __name__ == "__main__":
    main()
