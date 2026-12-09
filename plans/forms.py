from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .calculator import calculate
from .models import Plan


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username',)


class PlanForm(forms.ModelForm):
    class Meta:
        model = Plan
        fields = ('name', 'sex', 'age', 'height_cm', 'weight_kg', 'activity', 'goal')

    def clean(self):
        data = super().clean()
        for f, lo, hi in (('age', 10, 100), ('height_cm', 100, 250), ('weight_kg', 30, 300)):
            v = data.get(f)
            if v is not None and not lo <= v <= hi:
                self.add_error(f, f'Must be between {lo} and {hi}.')
        return data

    def save(self, commit=True):
        plan = super().save(commit=False)
        r = calculate(plan.sex, plan.age, plan.height_cm, plan.weight_kg, plan.activity, plan.goal)
        plan.bmr, plan.tdee, plan.calories = r['bmr'], r['tdee'], r['calories']
        plan.protein_g, plan.carbs_g, plan.fat_g = r['protein'], r['carbs'], r['fat']
        if commit:
            plan.save()
        return plan
