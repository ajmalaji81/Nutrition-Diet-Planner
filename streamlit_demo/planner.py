"""Core calculations for the Nutrition Diet Planner."""

ACTIVITY = {
    "Sedentary": 1.2,
    "Light (1-3 days/week)": 1.375,
    "Moderate (3-5 days/week)": 1.55,
    "Active (6-7 days/week)": 1.725,
}
GOALS = {"Lose weight": -500, "Maintain": 0, "Gain weight": 400}


def calculate(sex, age, height, weight, activity, goal):
    """Mifflin-St Jeor BMR, TDEE and a 30/40/30 protein/carb/fat split."""
    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if sex == "Male" else -161)
    tdee = bmr * ACTIVITY[activity]
    calories = round(tdee + GOALS[goal])
    return {
        "bmr": round(bmr),
        "tdee": round(tdee),
        "calories": calories,
        "protein": round(calories * 0.30 / 4),
        "carbs": round(calories * 0.40 / 4),
        "fat": round(calories * 0.30 / 9),
    }
