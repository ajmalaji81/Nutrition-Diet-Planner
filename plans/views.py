from django.contrib.auth import login
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import PlanForm, SignupForm
from .mealplan import build_week
from .models import Plan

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
    return render(request, 'plan_detail.html', {'plan': plan, 'days': days, 'avg': avg, 'next_v': shuffle + 1})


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
