# Nutrition Diet Planner

A simple, dependency-free web app that estimates your daily calorie needs and suggests a macronutrient split based on your goal.

## Features
- BMR calculation (Mifflin-St Jeor equation)
- TDEE based on activity level
- Goal adjustment: lose, maintain or gain weight
- Daily protein / carbs / fat targets in grams

## Getting started
No build step required. Open `index.html` in a browser, or serve the folder:

```bash
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Project structure
```
index.html   # page markup
style.css    # styling
app.js       # calculation logic
```

## Roadmap
- Meal planner and food database
- Save plans locally
- Weekly shopping list

## Disclaimer
Estimates are for general information only and are not medical advice.

## License
MIT
