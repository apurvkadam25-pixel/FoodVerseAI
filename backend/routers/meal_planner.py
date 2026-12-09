from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/meal-planner", tags=["Personalized Meal Planner"])


class UserProfileRequest(BaseModel):
    name: str = "User"
    goal: str = "balanced"  # e.g., weight_loss, muscle_gain, balanced
    diet_type: str = "vegetarian"  # e.g., vegetarian, vegan, high_protein, non_veg
    allergies: list[str] = []
    daily_calorie_target: int = 2000


def process_user_profile(profile: UserProfileRequest) -> dict:
    goal_clean = profile.goal.strip().lower()
    if goal_clean == "weight_loss":
        calorie_adjustment = -300
        focus = "High fiber, moderate protein, and slight calorie deficit"
    elif goal_clean == "muscle_gain":
        calorie_adjustment = 300
        focus = "Higher protein and complex carbs for recovery and growth"
    else:
        calorie_adjustment = 0
        focus = "Balanced macros with whole foods and steady energy"

    adjusted_calories = max(1200, profile.daily_calorie_target + calorie_adjustment)
    clean_allergies = [item.strip().lower() for item in profile.allergies if item.strip()]

    return {
        "user_name": profile.name,
        "goal": profile.goal,
        "diet_type": profile.diet_type,
        "excluded_allergens": clean_allergies,
        "target_calories": adjusted_calories,
        "nutrition_focus": focus,
    }


def build_daily_meal_plan(processed_profile: dict) -> dict:
    target_cal = processed_profile["target_calories"]
    diet = processed_profile["diet_type"].lower()
    allergens = processed_profile["excluded_allergens"]

    breakfast_cal = round(target_cal * 0.25)
    lunch_cal = round(target_cal * 0.35)
    dinner_cal = round(target_cal * 0.30)
    snack_cal = max(0, target_cal - (breakfast_cal + lunch_cal + dinner_cal))

    if "vegan" in diet:
        meals = [
            {"meal": "Breakfast", "dish": "Oats chia bowl with berries & seeds", "calories": breakfast_cal},
            {"meal": "Lunch", "dish": "Lentil & quinoa bowl with roasted veggies", "calories": lunch_cal},
            {"meal": "Snack", "dish": "Roasted chickpeas & apple slices", "calories": snack_cal},
            {"meal": "Dinner", "dish": "Tofu stir-fry with brown rice", "calories": dinner_cal},
        ]
    elif "non_veg" in diet or "non-veg" in diet:
        meals = [
            {"meal": "Breakfast", "dish": "Vegetable egg scramble & whole-grain toast", "calories": breakfast_cal},
            {"meal": "Lunch", "dish": "Grilled chicken/fish, brown rice & salad", "calories": lunch_cal},
            {"meal": "Snack", "dish": "Greek yogurt or fruit & nuts", "calories": snack_cal},
            {"meal": "Dinner", "dish": "Lean protein curry with sautéed greens", "calories": dinner_cal},
        ]
    else:
        meals = [
            {"meal": "Breakfast", "dish": "Moong dal chilla or veggie poha with curd", "calories": breakfast_cal},
            {"meal": "Lunch", "dish": "Paneer/dal, roti/brown rice & mixed salad", "calories": lunch_cal},
            {"meal": "Snack", "dish": "Fruit bowl & roasted makhana/nuts", "calories": snack_cal},
            {"meal": "Dinner", "dish": "Vegetable & paneer/tofu soup with stir-fried veggies", "calories": dinner_cal},
        ]

    # Basic allergen filter note
    filtered_meals = []
    for m in meals:
        dish_lower = m["dish"].lower()
        if any(a in dish_lower for a in allergens):
            m = {**m, "note": f"Swap out {allergens} ingredient for a safe alternative."}
        filtered_meals.append(m)

    return {
        "meals": filtered_meals,
        "adaptive_tip": (
            f"Adjusted for '{processed_profile['goal']}' ({target_cal} kcal/day). "
            "Adjust portion sizes slightly if activity level changes."
        ),
    }


@router.post("/profile")
def save_and_process_profile(payload: UserProfileRequest):
    return process_user_profile(payload)


@router.post("/generate")
def generate_meal_plan(payload: UserProfileRequest):
    processed = process_user_profile(payload)
    plan = build_daily_meal_plan(processed)
    return {
        "profile": processed,
        "meal_plan": plan["meals"],
        "adaptive_tip": plan["adaptive_tip"],
    }