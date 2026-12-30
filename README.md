# Nutrition Diet Planner

A Django web app where users sign up, calculate daily calorie and macro targets (Mifflin-St Jeor, 30/40/30 split) for their goal, and save their plans.

## Features
- Signup, login and logout
- Create and save nutrition plans per user
- Dashboard with saved plans; plans are private to their owner
- Food preference (vegan / vegetarian / eggetarian / non-vegetarian) and allergies to avoid (gluten, dairy, egg, peanuts, tree nuts, soy, fish, shellfish)
- 7-day meal plan (breakfast, lunch, snack, dinner) with portions and calories, protein, carbs, fat and fibre per item, meal and day; a Shuffle button gives a new variation
- Food diary: log what you eat each day (search a food, set the amount in grams, pick the meal), see calories, protein, carbs, fat and fibre against your plan's targets, browse other days, and see the last 7 days
- "+ Log" button on every meal of a generated plan copies it into today's diary
- "My foods": add your own foods from a label (per 100 g); they are private to you
- Admin panel at `/admin/` (the food database is editable there)

### Food data
`plans/data/foods.json` holds about 60 common foods (including Indian staples) with typical per-100 g values. They are approximations from general food-composition knowledge, not lab data, and the file is loaded automatically by a migration (`python manage.py load_foods` refreshes it). Vitamins and minerals are not included yet. To get authoritative data, import from USDA FoodData Central, Open Food Facts or IFCT, which are open sources. Their terms differ from scraping a commercial site.

## Run locally
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```
Open http://127.0.0.1:8000. Run tests with `python manage.py test`.

Dates use `DJANGO_TIME_ZONE` (default `Asia/Kolkata`) to decide which day an entry belongs to.

## Configuration (environment variables)
| Variable | Default | Purpose |
|---|---|---|
| `DJANGO_SECRET_KEY` | insecure dev key | **Set in production** |
| `DJANGO_DEBUG` | `1` | Set `0` in production |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated hosts |

## Structure
```
config/          # Django settings and URLs
plans/           # app: models, forms, views, calculator, tests
templates/       # HTML templates
static/          # CSS
streamlit_demo/  # original Streamlit prototype
```

## Roadmap
- Stripe subscriptions (free / paid tiers)
- Food database and weekly meal plans
- PostgreSQL and production deployment (Render / Railway)

## Disclaimer
Estimates are for general information only and are not medical advice.

## License
MIT

## Deploy on Render (no local Python needed)
1. Push this repo to GitHub (done) and sign in at https://render.com with GitHub.
2. New → **Blueprint**, select this repo, and click **Apply**. `render.yaml` creates the web service and a free PostgreSQL database.
3. When the build finishes, open the `onrender.com` URL.

## Deploy on a VPS (Hostinger, DigitalOcean, etc.)
On an Ubuntu/Debian server, as root:
```bash
curl -fsSL https://raw.githubusercontent.com/ajmalaji81/Nutrition-Diet-Planner/main/deploy/setup.sh -o setup.sh
bash setup.sh            # or: bash setup.sh yourdomain.com
```
This installs nginx and gunicorn, creates a systemd service, and serves the app on port 80. Re-run it to update. Settings live in `/etc/nutriplan.env`.

## Run with Docker (behind Traefik)
```bash
cp .env.example .env     # then edit DJANGO_SECRET_KEY, DOMAIN and hosts
docker compose up -d --build
```
The container is named `nutrition-diet-planner`. It publishes no ports: an existing Traefik reverse proxy (entrypoint `websecure`, certificate resolver `letsencrypt`) routes `DOMAIN` to it, via the labels in `docker-compose.yml`. The domain's DNS A record must point to the server, and hostnames cannot contain underscores. Data lives in the `nutrition-data` volume. Update with `git pull && docker compose up -d --build`.
