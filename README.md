# Nutrition Diet Planner

A Streamlit web app that estimates your daily calorie needs and suggests a macronutrient split based on your goal.

## Features
- BMR calculation (Mifflin-St Jeor equation)
- TDEE based on activity level
- Goal adjustment: lose, maintain or gain weight
- Daily protein / carbs / fat targets in grams

## Getting started
```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the tests with `pytest`.

## Project structure
```
app.py            # Streamlit UI
planner.py        # calculation logic
test_planner.py   # tests
requirements.txt
```

## Roadmap
- Meal planner and food database
- Save plans locally
- Weekly shopping list

## Disclaimer
Estimates are for general information only and are not medical advice.

## License
MIT
