import datetime

from django.contrib import messages
from django.contrib.auth import login
from django.db.models import ProtectedError
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import CustomFoodForm, LogForm, PlanForm, SignupForm, foods_for
from .mealplan import build_week
from .models import Food, FoodLog, Plan

MAX_PLANS = 20


def home(request):
    return render(request, 'home.html')


def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('dashboard')
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def dashboard(request):
    return render(request, 'dashboard.html', {'plans': request.user.plans.all()})


@login_required
def plan_new(request):
    form = PlanForm(request.POST or None)
    if request.method == 'POST' and request.user.plans.count() >= MAX_PLANS:
        form.add_error(None, f'You can save up to {MAX_PLANS} plans. Delete one to add another.')
    elif request.method == 'POST' and form.is_valid():
        plan = form.save(commit=False)
        plan.user = request.user
        form.instance = plan
        plan = form.save()
        return redirect('plan_detail', pk=plan.pk)
    return render(request, 'plan_form.html', {'form': form})


@login_required
def plan_detail(request, pk):
    plan = get_object_or_404(Plan, pk=pk, user=request.user)
    try:
        shuffle = int(request.GET.get('v', 0))
    except ValueError:
        shuffle = 0
    days = build_week(plan, shuffle)
    avg = {k: round(sum(d[k] for d in days) / 7) for k in ('kcal', 'protein', 'carbs', 'fat', 'fiber')}
    return render(request, 'plan_detail.html', {'plan': plan, 'days': days, 'avg': avg, 'next_v': shuffle + 1, 'cur_v': shuffle})


@login_required
@require_POST
def plan_delete(request, pk):
    get_object_or_404(Plan, pk=pk, user=request.user).delete()
    return redirect('dashboard')


def service_worker(request):
    js = """
const C='nutriplan-v1';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(clients.claim()));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  e.respondWith(fetch(e.request).then(r=>{
    if(new URL(e.request.url).pathname.startsWith('/static/')){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c));}
    return r;
  }).catch(()=>caches.match(e.request)));
});
"""
    return HttpResponse(js, content_type='application/javascript')


# ---------- food diary ----------
PLAN_MEAL_KEYS = ['breakfast', 'lunch', 'snack', 'dinner']  # same order as mealplan.MEALS
NUTRIENTS = ('kcal', 'protein', 'carbs', 'fat', 'fiber')


def _parse_date(raw):
    try:
        return datetime.date.fromisoformat(raw)
    except (TypeError, ValueError):
        return timezone.localdate()


def _sum(logs):
    return {k: round(sum(getattr(entry, k) for entry in logs)) for k in NUTRIENTS}


def _pct(value, target):
    return min(100, round(value * 100 / target)) if target else 0


@login_required
def tracker(request):
    day = _parse_date(request.GET.get('date'))
    form = LogForm(request.POST or None, user=request.user, initial={'meal': 'breakfast'})
    if request.method == 'POST':
        day = _parse_date(request.POST.get('date'))
        if form.is_valid():
            FoodLog.objects.create(user=request.user, date=day, **form.cleaned_data)
            return redirect(f"{request.path}?date={day.isoformat()}")

    logs = list(request.user.food_logs.filter(date=day).select_related('food'))
    totals = _sum(logs)
    plan = request.user.plans.first()  # newest plan is the target
    target = {'kcal': plan.calories, 'protein': plan.protein_g, 'carbs': plan.carbs_g, 'fat': plan.fat_g} if plan else None
    bars = None
    if target:
        bars = [{'label': label, 'key': k, 'value': totals[k], 'target': target[k], 'pct': _pct(totals[k], target[k]),
                 'over': totals[k] > target[k] * 1.1}
                for label, k in (('Calories', 'kcal'), ('Protein', 'protein'), ('Carbs', 'carbs'), ('Fat', 'fat'))]

    meals = [{'key': key, 'label': label, 'entries': [e for e in logs if e.meal == key]} for key, label in FoodLog.MEALS]
    for m in meals:
        m['kcal'] = round(sum(e.kcal for e in m['entries']))

    week_start = day - datetime.timedelta(days=6)
    week_logs = request.user.food_logs.filter(date__range=(week_start, day)).select_related('food')
    per_day = {}
    for entry in week_logs:
        per_day[entry.date] = per_day.get(entry.date, 0) + entry.kcal
    week = []
    for i in range(7):
        d = week_start + datetime.timedelta(days=i)
        k = round(per_day.get(d, 0))
        week.append({'date': d, 'kcal': k, 'pct': _pct(k, target['kcal']) if target else 0})

    return render(request, 'tracker.html', {
        'day': day, 'is_today': day == timezone.localdate(),
        'prev_day': day - datetime.timedelta(days=1), 'next_day': day + datetime.timedelta(days=1),
        'form': form, 'foods': foods_for(request.user), 'meals': meals, 'totals': totals, 'plan': plan,
        'bars': bars, 'week': week, 'has_logs': bool(logs),
    })


@login_required
@require_POST
def log_delete(request, pk):
    entry = get_object_or_404(FoodLog, pk=pk, user=request.user)
    day = entry.date
    entry.delete()
    return redirect(f"{reverse('tracker')}?date={day.isoformat()}")


@login_required
@require_POST
def plan_log_meal(request, pk):
    """Copy one meal of a generated plan into today's food diary."""
    plan = get_object_or_404(Plan, pk=pk, user=request.user)
    try:
        v, day_n, meal_i = (int(request.POST.get(k, 0)) for k in ('v', 'day', 'meal'))
        meal = build_week(plan, v)[day_n - 1]['meals'][meal_i]
    except (ValueError, IndexError):
        return redirect('plan_detail', pk=plan.pk)
    today = timezone.localdate()
    for item in meal['items']:
        FoodLog.objects.create(user=request.user, food=item['food'], grams=item['grams'], date=today,
                               meal=PLAN_MEAL_KEYS[meal_i])
    messages.success(request, f"{meal['label']} added to today's diary.")
    return redirect(f"{reverse('tracker')}?date={today.isoformat()}")


@login_required
def my_foods(request):
    form = CustomFoodForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Food saved. You can now log it in your diary.')
        return redirect('my_foods')
    return render(request, 'my_foods.html', {'form': form, 'foods': request.user.custom_foods.all()})


@login_required
@require_POST
def food_delete(request, pk):
    food = get_object_or_404(Food, pk=pk, owner=request.user)
    try:
        food.delete()
    except ProtectedError:
        messages.error(request, 'This food is used in your diary, so it cannot be deleted. Delete those entries first.')
    return redirect('my_foods')
