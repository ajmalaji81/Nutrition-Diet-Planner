from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .calculator import calculate
from .models import ALLERGY_CHOICES, Plan


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username',)


class PlanForm(forms.ModelForm):
    diet = forms.ChoiceField(choices=Plan._meta.get_field('diet').choices, widget=forms.RadioSelect, initial='veg',
                             label='Food preference')
    allergies = forms.MultipleChoiceField(choices=ALLERGY_CHOICES, widget=forms.CheckboxSelectMultiple,
                                          required=False, label='Allergies to avoid')

    class Meta:
        model = Plan
        fields = ('name', 'sex', 'age', 'height_cm', 'weight_kg', 'activity', 'goal', 'diet', 'allergies')

    def clean_allergies(self):
        return ','.join(self.cleaned_data['allergies'])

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
