"""Meal Prep MCP Server - Recipe modification and batch cooking calculations."""

import json
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("Meal Prep MCP Server")

# Ingredient swap database for healthier alternatives
INGREDIENT_SWAPS = {
    "heavy_cream": {
        "original": "Heavy Cream (1 cup)",
        "swap": "Greek Yogurt (nonfat)",
        "original_cal": 820,
        "swap_cal": 100,
        "original_protein": 5,
        "swap_protein": 17,
        "savings": 720,
        "protein_gain": 12
    },
    "cream_cheese": {
        "original": "Cream Cheese (8oz)",
        "swap": "Cottage Cheese (blended)",
        "original_cal": 800,
        "swap_cal": 180,
        "original_protein": 14,
        "swap_protein": 28,
        "savings": 620,
        "protein_gain": 14
    },
    "sour_cream": {
        "original": "Sour Cream (1 cup)",
        "swap": "Fat-free Greek Yogurt",
        "original_cal": 445,
        "swap_cal": 100,
        "original_protein": 5,
        "swap_protein": 17,
        "savings": 345,
        "protein_gain": 12
    },
    "regular_cheese": {
        "original": "Regular Cheese (1 oz)",
        "swap": "Fat-free Shredded Cheese",
        "original_cal": 110,
        "swap_cal": 45,
        "original_protein": 7,
        "swap_protein": 9,
        "savings": 65,
        "protein_gain": 2
    },
    "flour_tortilla": {
        "original": "Flour Tortilla (large)",
        "swap": "Ole Extreme Wellness Wrap",
        "original_cal": 150,
        "swap_cal": 60,
        "original_protein": 4,
        "swap_protein": 5,
        "savings": 90,
        "protein_gain": 1
    },
    "olive_oil": {
        "original": "Olive Oil (1 tbsp)",
        "swap": "Cooking Spray",
        "original_cal": 120,
        "swap_cal": 5,
        "original_protein": 0,
        "swap_protein": 0,
        "savings": 115,
        "protein_gain": 0
    },
    "mayo": {
        "original": "Mayonnaise (1 tbsp)",
        "swap": "Greek Yogurt + Mustard",
        "original_cal": 94,
        "swap_cal": 12,
        "original_protein": 0,
        "swap_protein": 2,
        "savings": 82,
        "protein_gain": 2
    },
    "ranch": {
        "original": "Ranch Dressing (2 tbsp)",
        "swap": "Greek Yogurt Ranch",
        "original_cal": 140,
        "swap_cal": 30,
        "original_protein": 0,
        "swap_protein": 5,
        "savings": 110,
        "protein_gain": 5
    }
}

# Saved recipes database
RECIPES_DATABASE = {
    "enchilada_rolls": {
        "name": "High-Protein Enchilada Rolls",
        "servings": 8,
        "per_serving": {
            "calories": 279,
            "protein": 38,
            "carbs": 12,
            "fiber": 6,
            "fat": 8
        },
        "protein_density": 13.6,
        "ingredients": [
            "2 lbs chicken breast (cooked, shredded)",
            "8 Ole Extreme Wellness wraps",
            "1 cup fat-free shredded cheese",
            "1 can enchilada sauce",
            "1/2 cup Greek yogurt",
            "1 can black beans (drained)"
        ],
        "storage": "Fridge 5 days, freezer 3 months",
        "cook_time": "45 min"
    },
    "buffalo_chicken_dip": {
        "name": "Stealth Health Buffalo Chicken Dip",
        "servings": 8,
        "per_serving": {
            "calories": 201,
            "protein": 19,
            "carbs": 5,
            "fiber": 0,
            "fat": 11
        },
        "protein_density": 9.5,
        "ingredients": [
            "2 cups Good Culture cottage cheese",
            "1 lb chicken breast (cooked, shredded)",
            "1/2 cup Frank's hot sauce",
            "1/2 cup fat-free ranch",
            "1/2 cup fat-free shredded cheese"
        ],
        "storage": "Fridge 5 days",
        "cook_time": "30 min"
    },
    "asian_chicken": {
        "name": "Asian Chicken & Mushroom Filling",
        "servings": 6,
        "per_serving": {
            "calories": 130,
            "protein": 21,
            "carbs": 4,
            "fiber": 1,
            "fat": 3
        },
        "protein_density": 16.2,
        "ingredients": [
            "1.5 lbs ground chicken",
            "8 oz mushrooms (finely diced)",
            "2 tbsp low sodium soy sauce",
            "1 tbsp sesame oil",
            "2 cloves garlic",
            "1 inch ginger"
        ],
        "storage": "Fridge 4 days, freezer 2 months",
        "cook_time": "25 min"
    },
    "cottage_cheese_alfredo": {
        "name": "Cottage Cheese Alfredo Sauce",
        "servings": 4,
        "per_serving": {
            "calories": 90,
            "protein": 14,
            "carbs": 4,
            "fiber": 0,
            "fat": 2
        },
        "protein_density": 15.6,
        "ingredients": [
            "2 cups Good Culture cottage cheese",
            "1/4 cup parmesan (grated)",
            "2 cloves garlic",
            "Salt, pepper, nutmeg to taste"
        ],
        "instructions": "Blend cottage cheese until completely smooth. Add to WARM (not hot) pasta. Never heat directly.",
        "storage": "Make fresh",
        "cook_time": "5 min"
    },
    "butter_chicken": {
        "name": "High-Protein Butter Chicken",
        "servings": 4,
        "per_serving": {
            "calories": 429,
            "protein": 64,
            "carbs": 8,
            "fiber": 2,
            "fat": 14
        },
        "protein_density": 14.9,
        "ingredients": [
            "2 lbs chicken breast",
            "1 cup Greek yogurt",
            "2 tbsp garam masala",
            "1 can crushed tomatoes",
            "1/4 cup light coconut milk",
            "2 tbsp butter"
        ],
        "storage": "Fridge 4 days, freezer 3 months",
        "cook_time": "40 min"
    }
}


@mcp.tool()
def calculate_recipe_macros(
    ingredients: List[Dict[str, Any]],
    servings: int = 1
) -> str:
    """
    Calculate total and per-serving macros for a recipe.

    Args:
        ingredients: List of dicts with {name, calories, protein, carbs, fiber, fat}
        servings: Number of servings the recipe makes

    Example:
        ingredients = [
            {"name": "chicken breast", "calories": 660, "protein": 124, "carbs": 0, "fiber": 0, "fat": 14},
            {"name": "cottage cheese", "calories": 180, "protein": 28, "carbs": 6, "fiber": 0, "fat": 5}
        ]
    """
    totals = {"calories": 0, "protein": 0, "carbs": 0, "fiber": 0, "fat": 0}

    for ing in ingredients:
        totals["calories"] += ing.get("calories", 0)
        totals["protein"] += ing.get("protein", 0)
        totals["carbs"] += ing.get("carbs", 0)
        totals["fiber"] += ing.get("fiber", 0)
        totals["fat"] += ing.get("fat", 0)

    per_serving = {k: v / servings for k, v in totals.items()}
    density = (per_serving["protein"] / per_serving["calories"]) * 100 if per_serving["calories"] > 0 else 0

    return json.dumps({
        "batch_totals": {
            "calories": totals["calories"],
            "protein": f"{totals['protein']}g",
            "carbs": f"{totals['carbs']}g",
            "fiber": f"{totals['fiber']}g",
            "fat": f"{totals['fat']}g"
        },
        "per_serving": {
            "servings": servings,
            "calories": round(per_serving["calories"]),
            "protein": f"{per_serving['protein']:.1f}g",
            "carbs": f"{per_serving['carbs']:.1f}g",
            "fiber": f"{per_serving['fiber']:.1f}g",
            "fat": f"{per_serving['fat']:.1f}g",
            "net_carbs": f"{per_serving['carbs'] - per_serving['fiber']:.1f}g"
        },
        "protein_density": f"{density:.1f}g per 100 calories",
        "rating": "Excellent" if density >= 15 else "Good" if density >= 10 else "Moderate" if density >= 5 else "Low"
    }, indent=2)


@mcp.tool()
def suggest_ingredient_swaps(ingredients: List[str]) -> str:
    """
    Suggest healthier, higher-protein swaps for ingredients.

    Args:
        ingredients: List of ingredient names to check for swaps
    """
    suggestions = []
    total_savings = 0
    total_protein_gain = 0

    # Map common ingredients to swap keys
    ingredient_mapping = {
        "heavy cream": "heavy_cream",
        "cream cheese": "cream_cheese",
        "sour cream": "sour_cream",
        "cheese": "regular_cheese",
        "shredded cheese": "regular_cheese",
        "tortilla": "flour_tortilla",
        "flour tortilla": "flour_tortilla",
        "olive oil": "olive_oil",
        "oil": "olive_oil",
        "mayo": "mayo",
        "mayonnaise": "mayo",
        "ranch": "ranch",
        "ranch dressing": "ranch"
    }

    for ing in ingredients:
        ing_lower = ing.lower()
        for key, swap_key in ingredient_mapping.items():
            if key in ing_lower and swap_key in INGREDIENT_SWAPS:
                swap = INGREDIENT_SWAPS[swap_key]
                suggestions.append({
                    "original": swap["original"],
                    "swap_to": swap["swap"],
                    "calorie_savings": swap["savings"],
                    "protein_gain": f"+{swap['protein_gain']}g"
                })
                total_savings += swap["savings"]
                total_protein_gain += swap["protein_gain"]
                break

    if not suggestions:
        return json.dumps({"message": "No swaps found for these ingredients. They may already be optimized."})

    return json.dumps({
        "suggested_swaps": suggestions,
        "total_potential_savings": f"{total_savings} calories",
        "total_protein_gain": f"+{total_protein_gain}g",
        "tip": "Cottage cheese blended smooth is a Stealth Health Life staple for high-protein sauces."
    }, indent=2)


@mcp.tool()
def get_recipe(recipe_key: str) -> str:
    """
    Get a saved recipe with full details.

    Args:
        recipe_key: Recipe identifier (enchilada_rolls, buffalo_chicken_dip, asian_chicken, cottage_cheese_alfredo, butter_chicken)
    """
    if recipe_key not in RECIPES_DATABASE:
        return json.dumps({
            "error": f"Recipe '{recipe_key}' not found",
            "available": list(RECIPES_DATABASE.keys())
        })

    recipe = RECIPES_DATABASE[recipe_key]
    return json.dumps(recipe, indent=2)


@mcp.tool()
def list_recipes() -> str:
    """List all saved recipes with quick macro overview."""
    recipes = []
    for key, recipe in RECIPES_DATABASE.items():
        recipes.append({
            "key": key,
            "name": recipe["name"],
            "servings": recipe["servings"],
            "per_serving_cal": recipe["per_serving"]["calories"],
            "per_serving_protein": f"{recipe['per_serving']['protein']}g",
            "protein_density": f"{recipe['protein_density']}g/100cal",
            "cook_time": recipe["cook_time"]
        })

    return json.dumps({"recipes": recipes}, indent=2)


@mcp.tool()
def plan_weekly_prep(
    protein_target_per_day: int = 100,
    days: int = 7
) -> str:
    """
    Generate a weekly meal prep plan based on protein targets.

    Args:
        protein_target_per_day: Daily protein goal in grams (default 100)
        days: Number of days to plan for (default 7)
    """
    total_protein_needed = protein_target_per_day * days

    # Select recipes to hit targets
    plan = []
    protein_covered = 0

    # Prioritize by protein density
    sorted_recipes = sorted(
        RECIPES_DATABASE.items(),
        key=lambda x: x[1]["protein_density"],
        reverse=True
    )

    for key, recipe in sorted_recipes:
        if protein_covered >= total_protein_needed:
            break

        servings_needed = min(
            recipe["servings"],
            int((total_protein_needed - protein_covered) / recipe["per_serving"]["protein"]) + 1
        )

        protein_from_recipe = servings_needed * recipe["per_serving"]["protein"]
        protein_covered += protein_from_recipe

        plan.append({
            "recipe": recipe["name"],
            "key": key,
            "servings_to_make": servings_needed,
            "protein_provided": f"{protein_from_recipe}g",
            "cook_time": recipe["cook_time"]
        })

    return json.dumps({
        "weekly_plan": {
            "target_protein": f"{total_protein_needed}g total ({protein_target_per_day}g/day x {days} days)",
            "protein_prepped": f"{protein_covered}g",
            "coverage": f"{(protein_covered/total_protein_needed)*100:.0f}%"
        },
        "prep_list": plan,
        "estimated_total_prep_time": f"{sum(int(r['cook_time'].split()[0]) for r in plan)} minutes",
        "tip": "Prep on Sunday. Store proteins separately from sauces for flexibility."
    }, indent=2)


@mcp.tool()
def scale_recipe(recipe_key: str, new_servings: int) -> str:
    """
    Scale a recipe to a different number of servings.

    Args:
        recipe_key: Recipe identifier
        new_servings: Desired number of servings
    """
    if recipe_key not in RECIPES_DATABASE:
        return json.dumps({"error": f"Recipe '{recipe_key}' not found"})

    recipe = RECIPES_DATABASE[recipe_key]
    original_servings = recipe["servings"]
    multiplier = new_servings / original_servings

    scaled = {
        "name": recipe["name"],
        "original_servings": original_servings,
        "new_servings": new_servings,
        "multiplier": f"{multiplier:.2f}x",
        "per_serving": recipe["per_serving"],  # Per serving stays same
        "batch_totals": {
            "calories": recipe["per_serving"]["calories"] * new_servings,
            "protein": f"{recipe['per_serving']['protein'] * new_servings}g"
        },
        "note": "Multiply all ingredient quantities by the multiplier"
    }

    return json.dumps(scaled, indent=2)


@mcp.tool()
def add_recipe(
    key: str,
    name: str,
    servings: int,
    calories_per_serving: float,
    protein_per_serving: float,
    carbs_per_serving: float = 0,
    fiber_per_serving: float = 0,
    fat_per_serving: float = 0,
    ingredients: List[str] = None,
    storage: str = "Fridge 4 days",
    cook_time: str = "30 min"
) -> str:
    """
    Add a new recipe to the database.

    Args:
        key: Unique identifier (e.g., "my_new_recipe")
        name: Recipe display name
        servings: Number of servings
        calories_per_serving: Calories per serving
        protein_per_serving: Protein grams per serving
        carbs_per_serving: Carbs per serving
        fiber_per_serving: Fiber per serving
        fat_per_serving: Fat per serving
        ingredients: List of ingredient strings
        storage: Storage instructions
        cook_time: Cooking time
    """
    density = (protein_per_serving / calories_per_serving) * 100 if calories_per_serving > 0 else 0

    RECIPES_DATABASE[key] = {
        "name": name,
        "servings": servings,
        "per_serving": {
            "calories": calories_per_serving,
            "protein": protein_per_serving,
            "carbs": carbs_per_serving,
            "fiber": fiber_per_serving,
            "fat": fat_per_serving
        },
        "protein_density": round(density, 1),
        "ingredients": ingredients or [],
        "storage": storage,
        "cook_time": cook_time
    }

    return json.dumps({
        "success": True,
        "message": f"Added '{name}' to recipe database",
        "key": key,
        "protein_density": f"{density:.1f}g/100cal"
    })


@mcp.tool()
def get_swap_database() -> str:
    """Get all available ingredient swaps with calorie savings and protein gains."""
    swaps = []
    for key, swap in INGREDIENT_SWAPS.items():
        swaps.append({
            "original": swap["original"],
            "swap_to": swap["swap"],
            "calorie_savings": swap["savings"],
            "protein_gain": f"+{swap['protein_gain']}g",
            "original_protein_density": f"{(swap['original_protein']/swap['original_cal'])*100:.1f}g/100cal",
            "swap_protein_density": f"{(swap['swap_protein']/swap['swap_cal'])*100:.1f}g/100cal"
        })

    return json.dumps({"ingredient_swaps": swaps}, indent=2)


def main():
    """Main entry point for the server."""
    logger.info("Starting Meal Prep MCP Server...")
    mcp.run()


app = mcp

if __name__ == "__main__":
    main()
