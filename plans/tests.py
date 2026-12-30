from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .calculator import calculate
from .models import Plan

DATA = dict(name='Test', sex='male', age=30, height_cm=170, weight_kg=70, activity='moderate', goal='maintain', diet='veg')


class CalculatorTests(TestCase):
    def test_bmr(self):
        assert calculate('male', 30, 170, 70, 'moderate', 'maintain')['bmr'] == 1618

    def test_lose_is_500_below(self):
        m = calculate('female', 30, 175, 80, 'moderate', 'maintain')
        l = calculate('female', 30, 175, 80, 'moderate', 'lose')
        assert m['calories'] - l['calories'] == 500


class FlowTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('a', password='pw12345!x')

    def test_login_required(self):
        r = self.client.get(reverse('dashboard'))
        self.assertEqual(r.status_code, 302)

    def test_signup_logs_in(self):
        r = self.client.post(reverse('signup'), {'username': 'bob', 'password1': 'Str0ng!pass9', 'password2': 'Str0ng!pass9'})
        self.assertRedirects(r, reverse('dashboard'))

    def test_create_plan(self):
        self.client.force_login(self.u)
        r = self.client.post(reverse('plan_new'), DATA)
        p = Plan.objects.get()
        self.assertRedirects(r, reverse('plan_detail', args=[p.pk]))
        self.assertEqual(p.calories, p.tdee)

    def test_invalid_age_rejected(self):
        self.client.force_login(self.u)
        self.client.post(reverse('plan_new'), {**DATA, 'age': 5})
        self.assertEqual(Plan.objects.count(), 0)

    def test_cannot_view_others_plan(self):
        other = User.objects.create_user('b', password='pw12345!x')
        self.client.force_login(other)
        self.client.post(reverse('plan_new'), DATA)
        p = Plan.objects.get()
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(reverse('plan_detail', args=[p.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('plan_delete', args=[p.pk])).status_code, 404)


from .mealplan import build_week, eligible_foods
from .models import Food


class MealPlanTests(TestCase):
    def make(self, diet='nonveg', allergies='', **kw):
        u = User.objects.create_user('m%d' % User.objects.count(), password='pw12345!x')
        d = dict(user=u, name='t', sex='male', age=30, height_cm=170, weight_kg=70, activity='moderate',
                 goal='maintain', diet=diet, allergies=allergies, bmr=1618, tdee=2507, calories=2507,
                 protein_g=188, carbs_g=251, fat_g=84)
        d.update(kw)
        return Plan.objects.create(**d)

    def foods_in_week(self, plan):
        return [i['food'] for day in build_week(plan) for m in day['meals'] for i in m['items']]

    def test_seed_loaded(self):
        self.assertGreater(Food.objects.count(), 50)

    def test_vegetarian_has_no_egg_or_meat(self):
        for f in self.foods_in_week(self.make('veg')):
            self.assertIn(f.diet, ('vegan', 'veg'))

    def test_vegan_has_no_dairy_or_egg(self):
        for f in self.foods_in_week(self.make('vegan')):
            self.assertEqual(f.diet, 'vegan')
            self.assertNotIn('dairy', f.allergen_set)

    def test_allergens_excluded(self):
        plan = self.make('nonveg', 'dairy,gluten,fish,shellfish,egg,peanut,nuts,soy')
        for f in self.foods_in_week(plan):
            self.assertFalse(f.allergen_set & set(plan.allergy_list))

    def test_every_meal_has_food_even_with_all_allergies(self):
        for diet in ('vegan', 'veg', 'egg', 'nonveg'):
            plan = self.make(diet, 'dairy,gluten,fish,shellfish,egg,peanut,nuts,soy')
            for day in build_week(plan):
                for m in day['meals']:
                    self.assertTrue(m['items'], (diet, m['label']))

    def test_calories_close_to_target(self):
        for diet in ('veg', 'nonveg'):
            plan = self.make(diet)
            days = build_week(plan)
            avg = sum(d['kcal'] for d in days) / 7
            self.assertLess(abs(avg - plan.calories) / plan.calories, 0.05, (diet, avg))

    def test_shuffle_changes_plan(self):
        plan = self.make('nonveg')
        a = [i['food'].pk for m in build_week(plan, 0)[0]['meals'] for i in m['items']]
        b = [i['food'].pk for m in build_week(plan, 1)[0]['meals'] for i in m['items']]
        self.assertNotEqual(a, b)

    def test_detail_page_renders_with_plan(self):
        plan = self.make('veg', 'dairy')
        self.client.force_login(plan.user)
        r = self.client.get(reverse('plan_detail', args=[plan.pk]))
        self.assertContains(r, '7-day meal plan')
        self.assertNotContains(r, 'Paneer')


class SafetyTests(TestCase):
    def test_calorie_floor_for_small_woman(self):
        r = calculate('female', 80, 155, 50, 'sedentary', 'lose')
        self.assertEqual(r['calories'], 1200)

    def test_calorie_floor_for_man(self):
        r = calculate('male', 70, 160, 50, 'sedentary', 'lose')
        self.assertEqual(r['calories'], 1500)

    def test_floor_does_not_lower_normal_targets(self):
        r = calculate('male', 30, 170, 70, 'moderate', 'maintain')
        self.assertEqual(r['calories'], r['tdee'])

    def test_minors_rejected(self):
        u = User.objects.create_user('kid', password='pw12345!x')
        self.client.force_login(u)
        self.client.post(reverse('plan_new'), {**DATA, 'age': 17})
        self.assertEqual(Plan.objects.count(), 0)

    def test_floor_notice_shown(self):
        u = User.objects.create_user('lowcal', password='pw12345!x')
        self.client.force_login(u)
        self.client.post(reverse('plan_new'), {**DATA, 'sex': 'female', 'age': 80, 'height_cm': 155,
                                               'weight_kg': 50, 'activity': 'sedentary', 'goal': 'lose'})
        p = Plan.objects.get()
        self.assertEqual(p.calories, 1200)
        r = self.client.get(reverse('plan_detail', args=[p.pk]))
        self.assertContains(r, 'minimum recommended daily intake')

    def test_plan_limit(self):
        from .views import MAX_PLANS
        u = User.objects.create_user('many', password='pw12345!x')
        self.client.force_login(u)
        for _ in range(MAX_PLANS + 2):
            self.client.post(reverse('plan_new'), DATA)
        self.assertEqual(Plan.objects.filter(user=u).count(), MAX_PLANS)


import datetime

from django.utils import timezone

from .models import FoodLog


class DiaryTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user('d1', password='pw12345!x')
        self.client.force_login(self.u)
        self.rice = Food.objects.get(name='Cooked white rice', owner=None)
        self.today = timezone.localdate()

    def add(self, **kw):
        data = {'food': self.rice.pk, 'meal': 'lunch', 'grams': 200, 'date': self.today.isoformat()}
        data.update(kw)
        return self.client.post(reverse('tracker'), data)

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('tracker')).status_code, 302)

    def test_add_entry_and_totals(self):
        r = self.add()
        self.assertEqual(r.status_code, 302)
        e = FoodLog.objects.get()
        self.assertEqual(round(e.kcal), 260)  # 130 kcal / 100 g x 200 g
        page = self.client.get(reverse('tracker'))
        self.assertContains(page, '260')
        self.assertContains(page, 'Cooked white rice')

    def test_targets_shown_from_latest_plan(self):
        self.client.post(reverse('plan_new'), DATA)
        plan = Plan.objects.get()
        self.add()
        page = self.client.get(reverse('tracker'))
        self.assertContains(page, f'of {plan.calories}')

    def test_invalid_grams_rejected(self):
        for g in (0, -5, 99999):
            self.add(grams=g)
        self.assertEqual(FoodLog.objects.count(), 0)

    def test_other_day_and_bad_date(self):
        yesterday = self.today - datetime.timedelta(days=1)
        self.add(date=yesterday.isoformat())
        self.assertEqual(FoodLog.objects.get().date, yesterday)
        today_page = self.client.get(reverse('tracker'))
        self.assertNotContains(today_page, 'Cooked white rice <small')
        self.assertEqual(self.client.get(reverse('tracker') + '?date=garbage').status_code, 200)

    def test_delete_own_entry_only(self):
        self.add()
        e = FoodLog.objects.get()
        other = User.objects.create_user('d2', password='pw12345!x')
        self.client.force_login(other)
        self.assertEqual(self.client.post(reverse('log_delete', args=[e.pk])).status_code, 404)
        self.client.force_login(self.u)
        self.client.post(reverse('log_delete', args=[e.pk]))
        self.assertEqual(FoodLog.objects.count(), 0)

    def test_custom_food_private_and_loggable(self):
        r = self.client.post(reverse('my_foods'), {'name': 'Mom dal', 'kcal': 120, 'protein': 8, 'carbs': 18,
                                                   'fat': 2, 'fiber': 4, 'serving': 150})
        self.assertEqual(r.status_code, 302)
        food = Food.objects.get(name='Mom dal')
        self.assertEqual(food.owner, self.u)
        self.add(food=food.pk, grams=150)
        self.assertEqual(FoodLog.objects.get().food, food)
        other = User.objects.create_user('d3', password='pw12345!x')
        self.client.force_login(other)
        page = self.client.get(reverse('tracker'))
        self.assertNotContains(page, 'Mom dal')
        self.client.post(reverse('tracker'), {'food': food.pk, 'meal': 'lunch', 'grams': 100, 'date': self.today.isoformat()})
        self.assertEqual(FoodLog.objects.filter(user=other).count(), 0)

    def test_custom_food_validation(self):
        bad = [dict(kcal=2000, protein=1, carbs=1, fat=1), dict(kcal=100, protein=60, carbs=60, fat=10),
               dict(kcal=-1, protein=1, carbs=1, fat=1)]
        for b in bad:
            self.client.post(reverse('my_foods'), {'name': 'x', 'fiber': 0, 'serving': 100, **b})
        self.assertEqual(Food.objects.filter(owner=self.u).count(), 0)

    def test_custom_foods_excluded_from_meal_plans(self):
        Food.objects.create(owner=self.u, name='Mine', role='protein', diet='vegan', kcal=100, protein=50,
                            carbs=1, fat=1, serving=100, meals='bld')
        plan = Plan.objects.create(user=self.u, name='t', sex='male', age=30, height_cm=170, weight_kg=70,
                                   activity='moderate', goal='maintain', diet='nonveg', bmr=1, tdee=1,
                                   calories=2500, protein_g=190, carbs_g=250, fat_g=80)
        names = {i['food'].name for d in build_week(plan) for m in d['meals'] for i in m['items']}
        self.assertNotIn('Mine', names)

    def test_delete_used_custom_food_is_blocked(self):
        food = Food.objects.create(owner=self.u, name='Mine', role='snack', diet='nonveg', kcal=100, protein=5,
                                   carbs=10, fat=2, serving=100)
        self.add(food=food.pk)
        self.client.post(reverse('food_delete', args=[food.pk]))
        self.assertTrue(Food.objects.filter(pk=food.pk).exists())

    def test_log_meal_from_plan(self):
        self.client.post(reverse('plan_new'), DATA)
        plan = Plan.objects.get()
        r = self.client.post(reverse('plan_log_meal', args=[plan.pk]), {'v': 0, 'day': 1, 'meal': 0})
        self.assertEqual(r.status_code, 302)
        logs = FoodLog.objects.filter(user=self.u)
        self.assertGreaterEqual(logs.count(), 2)
        self.assertEqual({e.meal for e in logs}, {'breakfast'})
        self.assertEqual(self.client.post(reverse('plan_log_meal', args=[plan.pk]), {'day': 99, 'meal': 9}).status_code, 302)

    def test_seed_still_idempotent(self):
        from .foods import load_seed
        before = Food.objects.filter(owner=None).count()
        Food.objects.create(owner=self.u, name='Cooked white rice', role='snack', diet='nonveg', kcal=1, protein=0,
                            carbs=0, fat=0, serving=100)
        load_seed()
        self.assertEqual(Food.objects.filter(owner=None).count(), before)
