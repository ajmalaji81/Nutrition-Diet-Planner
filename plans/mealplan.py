"""Builds a 7-day meal plan from the food database, honouring diet and allergies."""
import random

from .models import Food

# diet rank: a food is allowed if its rank <= the user's diet rank
RANK = {'vegan': 0, 'veg': 1, 'egg': 2, 'nonveg': 3}
MEALS = [  # (label, letter, share of daily kcal/protein, slots)
    ('Breakfast', 'b', 0.25, ['carb', 'protein', 'fruit']),
    ('Lunch', 'l', 0.33, ['carb', 'protein', 'veg']),
    ('Snack', 's', 0.12, ['fruit', 'snack']),
    ('Dinner', 'd', 0.30, ['carb', 'protein', 'veg']),
]


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _item(food, grams):
    g = max(5, int(round(grams / 5.0)) * 5)
    k = g / 100
    return {'food': food, 'grams': g, 'kcal': food.kcal * k, 'protein': food.protein * k,
            'carbs': food.carbs * k, 'fat': food.fat * k, 'fiber': food.fiber * k}


def eligible_foods(diet, allergies):
    allergies = set(allergies)
    return [f for f in Food.objects.all()
            if RANK[f.diet] <= RANK[diet] and not (f.allergen_set & allergies)]


def build_week(plan, seed=0, foods=None):
    foods = eligible_foods(plan.diet, plan.allergy_list) if foods is None else foods
    rng = random.Random(f'{plan.pk}-{seed}')
    last = {}
    days = []
    for d in range(7):
        meals = []
        for label, letter, share, slots in MEALS:
            kcal_t, prot_t = plan.calories * share, plan.protein_g * share
            picks = {}
            for slot in slots:
                opts = [f for f in foods if f.role == slot and letter in f.meals]
                if not opts:
                    continue
                fresh = [f for f in opts if f.pk != last.get((letter, slot))]
                picks[slot] = rng.choice(fresh or opts)
                last[(letter, slot)] = picks[slot].pk
            items = {}
            for slot in ('veg', 'fruit', 'snack'):
                if slot in picks and not (slot == 'snack'):
                    items[slot] = _item(picks[slot], picks[slot].serving)
            if 'protein' in picks:
                f = picks['protein']
                items['protein'] = _item(f, _clamp(prot_t * 0.95 / (f.protein / 100), f.serving * 0.5, f.serving * 3.5))
            used = sum(i['kcal'] for i in items.values())
            if 'carb' in picks:
                f = picks['carb']
                items['carb'] = _item(f, _clamp((kcal_t - used) / (f.kcal / 100), f.serving * 0.3, f.serving * 3))
                used += items['carb']['kcal']
            if 'snack' in picks:
                f = picks['snack']
                used = sum(i['kcal'] for i in items.values())
                items['snack'] = _item(f, _clamp((kcal_t - used) / (f.kcal / 100), f.serving * 0.5, f.serving * 2))
            order = [items[s] for s in ('carb', 'protein', 'veg', 'fruit', 'snack') if s in items]
            meals.append({'label': label, 'items': order})
        # scale the whole day so calories land on target (bounded, to keep portions sensible)
        actual = sum(i['kcal'] for m in meals for i in m['items'])
        if actual:
            factor = _clamp(plan.calories / actual, 0.6, 1.6)
            for m in meals:
                m['items'] = [_item(i['food'], i['grams'] * factor) for i in m['items']]
        for m in meals:
            m.update(label=m['label'], **_totals(m['items']))
        day_items = [i for m in meals for i in m['items']]
        days.append({'n': d + 1, 'meals': meals, **_totals(day_items)})
    return days


def _totals(items):
    t = {k: round(sum(i[k] for i in items)) for k in ('kcal', 'protein', 'carbs', 'fat', 'fiber')}
    return {'kcal': t['kcal'], 'protein': t['protein'], 'carbs': t['carbs'], 'fat': t['fat'], 'fiber': t['fiber']}
