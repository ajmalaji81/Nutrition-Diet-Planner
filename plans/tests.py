from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .calculator import calculate
from .models import Plan

DATA = dict(name='Test', sex='male', age=30, height_cm=170, weight_kg=70, activity='moderate', goal='maintain')


class CalculatorTests(TestCase):
    def test_bmr(self):
        assert calculate('male', 30, 170, 70, 'moderate', 'maintain')['bmr'] == 1618

    def test_lose_is_500_below(self):
        m = calculate('female', 30, 165, 60, 'sedentary', 'maintain')
        l = calculate('female', 30, 165, 60, 'sedentary', 'lose')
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
