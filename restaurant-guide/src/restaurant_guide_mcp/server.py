"""Restaurant Guide MCP Server - Find macro-friendly restaurant options."""

import json
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("Restaurant Guide MCP Server")

# Dietary constraints
ALLOWED_PROTEINS = ["chicken", "turkey", "eggs"]
FORBIDDEN_PROTEINS = ["fish", "seafood", "shrimp", "salmon", "tuna", "beef", "steak", "pork", "bacon", "ham", "lamb", "shellfish", "crab", "lobster"]

# Restaurant type strategies
CUISINE_STRATEGIES = {
    "italian": {
        "best_options": [
            {"dish": "Chicken Parmigiana", "est_cal": 650, "protein": 45, "notes": "Breading adds ~150 cal"},
            {"dish": "Grilled Chicken with Vegetables", "est_cal": 450, "protein": 42, "notes": "Best choice"},
            {"dish": "Chicken Piccata", "est_cal": 550, "protein": 40, "notes": "Watch the butter"},
            {"dish": "Chicken Caesar Salad", "est_cal": 500, "protein": 38, "notes": "Dressing on side"}
        ],
        "avoid": ["Pasta primavera (no protein)", "Seafood dishes", "Veal/beef dishes"],
        "modifications": ["Sauce on the side", "Can I substitute chicken for seafood?", "Light on the oil/butter"]
    },
    "mexican": {
        "best_options": [
            {"dish": "Chicken Fajitas (no tortillas)", "est_cal": 400, "protein": 40, "notes": "Skip or limit tortillas"},
            {"dish": "Grilled Chicken Tacos (corn)", "est_cal": 450, "protein": 35, "notes": "Corn > flour"},
            {"dish": "Chicken Burrito Bowl (no rice)", "est_cal": 500, "protein": 42, "notes": "Extra protein, no rice"},
            {"dish": "Chicken Tostada Salad", "est_cal": 480, "protein": 36, "notes": "Watch the shell"}
        ],
        "avoid": ["Fish tacos", "Carnitas (pork)", "Carne asada (beef)"],
        "modifications": ["No sour cream or Greek yogurt if available", "Light cheese", "Double chicken, no rice"]
    },
    "asian": {
        "best_options": [
            {"dish": "Chicken Stir-fry (sauce on side)", "est_cal": 400, "protein": 35, "notes": "Ask for sauce on side"},
            {"dish": "Chicken Lettuce Wraps", "est_cal": 350, "protein": 30, "notes": "Great choice"},
            {"dish": "Steamed Chicken and Vegetables", "est_cal": 300, "protein": 35, "notes": "Best for macros"},
            {"dish": "Chicken Satay", "est_cal": 400, "protein": 32, "notes": "Light on peanut sauce"}
        ],
        "avoid": ["Sweet sauces (teriyaki = sugar)", "Fried dishes (General Tso's)", "Seafood dishes"],
        "modifications": ["Steamed instead of fried", "Sauce on the side", "Chicken instead of shrimp"]
    },
    "american": {
        "best_options": [
            {"dish": "Rotisserie Chicken (half)", "est_cal": 500, "protein": 50, "notes": "Excellent choice"},
            {"dish": "Grilled Chicken Salad", "est_cal": 450, "protein": 40, "notes": "Dressing on side"},
            {"dish": "Chicken Sandwich (lettuce wrap)", "est_cal": 400, "protein": 38, "notes": "Skip the bun"},
            {"dish": "Chicken Wings (not breaded)", "est_cal": 500, "protein": 35, "notes": "No breading"}
        ],
        "avoid": ["Burgers (beef)", "Fish and chips", "Ribs (pork)"],
        "modifications": ["Lettuce wrap instead of bun", "Dressing on the side", "Grilled instead of fried"]
    },
    "steakhouse": {
        "best_options": [
            {"dish": "Roasted Chicken", "est_cal": 550, "protein": 52, "notes": "Often overlooked option"},
            {"dish": "Grilled Chicken Breast", "est_cal": 400, "protein": 45, "notes": "Ask if available"},
            {"dish": "Chicken Caesar", "est_cal": 500, "protein": 40, "notes": "Dressing on side"}
        ],
        "avoid": ["All steaks (beef)", "Pork chops", "Seafood tower"],
        "modifications": ["Double the vegetables", "Can you do chicken instead?", "Sauce on the side"]
    }
}

# Visited restaurants database
VISITED_RESTAURANTS = {
    "bernies_brooklyn": {
        "name": "Bernie's",
        "location": "Brooklyn",
        "cuisine": "american",
        "best_for_macros": "Grilled Chicken Paillard with salad",
        "est_macros": {"calories": 500, "protein": 44},
        "notes": "Good date night spot"
    },
    "stagioni": {
        "name": "Stagioni",
        "location": "NYC",
        "cuisine": "italian",
        "best_for_macros": "Check for grilled chicken secondi",
        "est_macros": {"calories": 500, "protein": 40},
        "notes": "Menu changes, ask about chicken options"
    },
    "westville": {
        "name": "Westville",
        "location": "Multiple NYC",
        "cuisine": "american",
        "best_for_macros": "Rotisserie chicken (half), market plates",
        "est_macros": {"calories": 550, "protein": 48},
        "notes": "Can customize protein + vegetable sides"
    },
    "bar_madonna": {
        "name": "Bar Madonna",
        "location": "Williamsburg",
        "cuisine": "italian",
        "best_for_macros": "Half chicken francese sandwich",
        "est_macros": {"calories": 600, "protein": 38},
        "notes": "Went off-plan with cocktails last visit"
    }
}

# Alcohol calorie reference
ALCOHOL_CALORIES = {
    "whiskey": {"serving": "1.5 oz", "calories": 100},
    "bourbon": {"serving": "1.5 oz", "calories": 100},
    "wine_red": {"serving": "5 oz glass", "calories": 125},
    "wine_white": {"serving": "5 oz glass", "calories": 120},
    "beer": {"serving": "12 oz", "calories": 150},
    "beer_light": {"serving": "12 oz", "calories": 100},
    "margarita": {"serving": "4 oz", "calories": 275},
    "cocktail_avg": {"serving": "1 drink", "calories": 200}
}


@mcp.tool()
def get_restaurant_recommendations(
    cuisine: str,
    current_calories: int = 0,
    current_protein: int = 0,
    calorie_target: int = 1250,
    protein_target: int = 100
) -> str:
    """
    Get macro-friendly recommendations for a cuisine type.

    Args:
        cuisine: Restaurant type (italian, mexican, asian, american, steakhouse)
        current_calories: Calories already consumed today
        current_protein: Protein already consumed today
        calorie_target: Daily calorie target
        protein_target: Daily protein target
    """
    cuisine_lower = cuisine.lower()

    # Map variations
    cuisine_map = {
        "italian": "italian",
        "mexican": "mexican",
        "tex-mex": "mexican",
        "asian": "asian",
        "chinese": "asian",
        "japanese": "asian",
        "thai": "asian",
        "american": "american",
        "gastropub": "american",
        "steakhouse": "steakhouse",
        "steak": "steakhouse"
    }

    mapped_cuisine = cuisine_map.get(cuisine_lower, "american")

    if mapped_cuisine not in CUISINE_STRATEGIES:
        return json.dumps({"error": f"Unknown cuisine. Available: {list(CUISINE_STRATEGIES.keys())}"})

    strategy = CUISINE_STRATEGIES[mapped_cuisine]
    cal_remaining = calorie_target - current_calories
    protein_remaining = protein_target - current_protein

    result = {
        "cuisine": mapped_cuisine,
        "budget": {
            "calories_remaining": cal_remaining,
            "protein_remaining": f"{protein_remaining}g"
        },
        "top_picks": strategy["best_options"],
        "recommended": strategy["best_options"][0]["dish"],
        "modifications_to_request": strategy["modifications"],
        "avoid": strategy["avoid"],
        "post_dinner_projection": {
            "if_you_order_top_pick": {
                "total_calories": current_calories + strategy["best_options"][0]["est_cal"],
                "total_protein": f"{current_protein + strategy['best_options'][0]['protein']}g",
                "vs_target": f"{((current_calories + strategy['best_options'][0]['est_cal']) / calorie_target) * 100:.0f}% of calorie target"
            }
        }
    }

    return json.dumps(result, indent=2)


@mcp.tool()
def analyze_menu_item(
    dish_name: str,
    cuisine: str = "american",
    has_sauce: bool = True,
    is_fried: bool = False,
    portion_size: str = "regular"
) -> str:
    """
    Estimate macros for a menu item based on description.

    Args:
        dish_name: Name of the dish
        cuisine: Restaurant cuisine type
        has_sauce: Whether the dish has sauce/dressing
        is_fried: Whether the protein is fried
        portion_size: small, regular, or large
    """
    # Base estimates for chicken dishes
    base_cal = 350
    base_protein = 35

    # Adjustments
    if is_fried:
        base_cal += 200
        notes = "Fried adds ~200 calories. Ask for grilled instead."
    else:
        notes = "Good choice being grilled/not fried."

    if has_sauce:
        base_cal += 100
        notes += " Sauce on side saves ~100 cal."

    size_multipliers = {"small": 0.7, "regular": 1.0, "large": 1.4}
    multiplier = size_multipliers.get(portion_size, 1.0)

    final_cal = int(base_cal * multiplier)
    final_protein = int(base_protein * multiplier)

    # Check for forbidden ingredients in name
    dish_lower = dish_name.lower()
    warnings = []
    for forbidden in FORBIDDEN_PROTEINS:
        if forbidden in dish_lower:
            warnings.append(f"Contains {forbidden} - not allowed per dietary restrictions")

    return json.dumps({
        "dish": dish_name,
        "estimated_macros": {
            "calories": final_cal,
            "protein": f"{final_protein}g"
        },
        "protein_density": f"{(final_protein/final_cal)*100:.1f}g/100cal",
        "notes": notes,
        "warnings": warnings if warnings else None,
        "modification_suggestions": [
            "Ask for sauce on the side",
            "Request grilled instead of fried" if is_fried else None,
            "Ask for extra vegetables instead of starch"
        ]
    }, indent=2)


@mcp.tool()
def plan_dinner_day(
    restaurant_cuisine: str,
    dinner_calories_budget: int = 800
) -> str:
    """
    Plan the day's eating around a dinner out.

    Args:
        restaurant_cuisine: Type of restaurant for dinner
        dinner_calories_budget: Calories to save for dinner (default 800)
    """
    pre_dinner_budget = 1250 - dinner_calories_budget
    pre_dinner_protein_target = 50  # Half before dinner

    plan = {
        "strategy": f"Save {dinner_calories_budget} calories for dinner",
        "before_dinner": {
            "calorie_budget": pre_dinner_budget,
            "protein_target": f"{pre_dinner_protein_target}g",
            "suggested_eating": [
                {"meal": "Fairlife Shake (12:30pm)", "calories": 150, "protein": "30g"},
                {"meal": "Small enchilada roll or Quest chips (3pm)", "calories": 280, "protein": "38g"}
            ],
            "pre_dinner_total": {
                "calories": 430,
                "protein": "68g"
            }
        },
        "dinner": {
            "budget": dinner_calories_budget,
            "protein_needed": f"~32g more to hit 100g",
            "cuisine": restaurant_cuisine,
            "go_to_order": CUISINE_STRATEGIES.get(restaurant_cuisine, CUISINE_STRATEGIES["american"])["best_options"][0]
        },
        "projected_day_total": {
            "calories": f"~{430 + 500}",
            "protein": f"~108g",
            "status": "On target"
        }
    }

    return json.dumps(plan, indent=2)


@mcp.tool()
def log_restaurant_visit(
    restaurant_name: str,
    location: str,
    cuisine: str,
    dish_ordered: str,
    est_calories: int,
    est_protein: int,
    notes: str = ""
) -> str:
    """
    Save a restaurant visit for future reference.

    Args:
        restaurant_name: Name of restaurant
        location: Location/neighborhood
        cuisine: Cuisine type
        dish_ordered: What you ordered
        est_calories: Estimated calories
        est_protein: Estimated protein
        notes: Any notes for next time
    """
    key = restaurant_name.lower().replace(" ", "_").replace("'", "")

    VISITED_RESTAURANTS[key] = {
        "name": restaurant_name,
        "location": location,
        "cuisine": cuisine,
        "best_for_macros": dish_ordered,
        "est_macros": {"calories": est_calories, "protein": est_protein},
        "notes": notes
    }

    return json.dumps({
        "success": True,
        "message": f"Saved {restaurant_name} to visited restaurants",
        "key": key,
        "recommendation_saved": dish_ordered
    })


@mcp.tool()
def get_visited_restaurants() -> str:
    """Get all previously visited restaurants with recommendations."""
    restaurants = []
    for key, rest in VISITED_RESTAURANTS.items():
        restaurants.append({
            "key": key,
            "name": rest["name"],
            "location": rest["location"],
            "cuisine": rest["cuisine"],
            "go_to_order": rest["best_for_macros"],
            "est_calories": rest["est_macros"]["calories"],
            "est_protein": f"{rest['est_macros']['protein']}g",
            "notes": rest["notes"]
        })

    return json.dumps({"visited_restaurants": restaurants}, indent=2)


@mcp.tool()
def calculate_alcohol_calories(drinks: List[Dict[str, Any]]) -> str:
    """
    Calculate total calories from alcohol.

    Args:
        drinks: List of dicts with {type, quantity}
        Example: [{"type": "whiskey", "quantity": 2}, {"type": "wine_red", "quantity": 1}]
    """
    total_cal = 0
    breakdown = []

    for drink in drinks:
        drink_type = drink.get("type", "cocktail_avg")
        quantity = drink.get("quantity", 1)

        if drink_type in ALCOHOL_CALORIES:
            cal = ALCOHOL_CALORIES[drink_type]["calories"] * quantity
            total_cal += cal
            breakdown.append({
                "drink": drink_type,
                "quantity": quantity,
                "calories": cal
            })
        else:
            # Default to average cocktail
            cal = 200 * quantity
            total_cal += cal
            breakdown.append({
                "drink": drink_type,
                "quantity": quantity,
                "calories": cal,
                "note": "Used average estimate"
            })

    return json.dumps({
        "breakdown": breakdown,
        "total_alcohol_calories": total_cal,
        "warning": "Zepbound can enhance alcohol effects. Pace accordingly." if total_cal > 200 else None
    }, indent=2)


@mcp.tool()
def get_alcohol_reference() -> str:
    """Get calorie reference for common alcoholic drinks."""
    return json.dumps({
        "alcohol_calories": ALCOHOL_CALORIES,
        "tip": "Account alcohol in daily calories. Zepbound interaction: enhanced effect, worse hangover."
    }, indent=2)


def main():
    """Main entry point for the server."""
    logger.info("Starting Restaurant Guide MCP Server...")
    mcp.run()


app = mcp

if __name__ == "__main__":
    main()
