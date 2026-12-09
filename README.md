# Nutrition Diet Planner

A Django web app where users sign up, calculate daily calorie and macro targets (Mifflin-St Jeor, 30/40/30 split) for their goal, and save their plans.

## Features
- Signup, login and logout
- Create and save nutrition plans per user
- Dashboard with saved plans; plans are private to their owner
- Admin panel at `/admin/`

## Run locally
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```
Open http://127.0.0.1:8000. Run tests with `python manage.py test`.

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
