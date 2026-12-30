from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .calculator import calculate
from django.db.models import Q

from .models import ALLERGY_CHOICES, Food, FoodLog, Plan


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
        for f, lo, hi in (('age', 18, 100), ('height_cm', 100, 250), ('weight_kg', 30, 300)):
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


def foods_for(user):
    """Built-in foods plus the user's own custom foods."""
    return Food.objects.filter(Q(owner__isnull=True) | Q(owner=user)).order_by('name')


class LogForm(forms.Form):
    food = forms.ModelChoiceField(queryset=Food.objects.none())
    meal = forms.ChoiceField(choices=FoodLog.MEALS)
    grams = forms.IntegerField(min_value=1, max_value=3000, label='Amount (g)')

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['food'].queryset = foods_for(user)


class CustomFoodForm(forms.ModelForm):
    class Meta:
        model = Food
        fields = ('name', 'kcal', 'protein', 'carbs', 'fat', 'fiber', 'serving')
        labels = {'kcal': 'Calories per 100 g', 'protein': 'Protein per 100 g (g)', 'carbs': 'Carbs per 100 g (g)',
                  'fat': 'Fat per 100 g (g)', 'fiber': 'Fibre per 100 g (g)', 'serving': 'Typical serving (g)'}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields['kcal'].help_text = ''
        self.fields['serving'].help_text = ''
        self.fields['serving'].initial = 100
        self.fields['fiber'].initial = 0

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if Food.objects.filter(owner=self.user, name__iexact=name).exists():
            raise forms.ValidationError('You already have a food with this name.')
        return name

    def clean(self):
        d = super().clean()
        vals = {k: d.get(k) for k in ('kcal', 'protein', 'carbs', 'fat', 'fiber')}
        if any(v is None for v in vals.values()):
            return d
        if any(v < 0 for v in vals.values()):
            raise forms.ValidationError('Values cannot be negative.')
        if vals['kcal'] > 900:
            self.add_error('kcal', 'No food has more than 900 kcal per 100 g.')
        if vals['protein'] + vals['carbs'] + vals['fat'] > 100.5:
            raise forms.ValidationError('Protein + carbs + fat cannot exceed 100 g per 100 g of food.')
        if not 1 <= (d.get('serving') or 0) <= 3000:
            self.add_error('serving', 'Enter a serving between 1 and 3000 g.')
        return d

    def save(self, commit=True):
        food = super().save(commit=False)
        food.owner = self.user
        food.role, food.diet, food.meals = 'snack', 'nonveg', ''
        if commit:
            food.save()
        return food
