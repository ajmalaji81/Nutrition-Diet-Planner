"""Core nutrition calculations (framework independent)."""

ACTIVITY = {
    'sedentary': ('Sedentary', 1.2),
    'light': ('Light (1-3 days/week)', 1.375),
    'moderate': ('Moderate (3-5 days/week)', 1.55),
    'active': ('Active (6-7 days/week)', 1.725),
}
GOALS = {
    'lose': ('Lose weight', -500),
    'maintain': ('Maintain', 0),
    'gain': ('Gain weight', 400),
}


MIN_CALORIES = {'female': 1200, 'male': 1500}  # common minimum daily intake guidance


def min_calories(sex):
    return MIN_CALORIES[sex]


def calculate(sex, age, height, weight, activity, goal):
    """Mifflin-St Jeor BMR, TDEE and a 30/40/30 protein/carb/fat split.

    Calories never go below a safe minimum, so a weight-loss deficit cannot
    produce a dangerously low target for small or older users."""
    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if sex == 'male' else -161)
    tdee = bmr * ACTIVITY[activity][1]
    calories = max(round(tdee + GOALS[goal][1]), min_calories(sex))
    return {
        'bmr': round(bmr),
        'tdee': round(tdee),
        'calories': calories,
        'protein': round(calories * 0.30 / 4),
        'carbs': round(calories * 0.40 / 4),
        'fat': round(calories * 0.30 / 9),
    }
