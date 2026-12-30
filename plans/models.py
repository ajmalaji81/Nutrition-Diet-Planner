from django.conf import settings
from django.db import models

from .calculator import ACTIVITY, GOALS, min_calories


class Food(models.Model):
    ROLES = [('carb', 'Carb'), ('protein', 'Protein'), ('veg', 'Vegetable'), ('fruit', 'Fruit'), ('snack', 'Snack')]
    DIETS = [('vegan', 'Vegan'), ('veg', 'Vegetarian'), ('egg', 'Eggetarian'), ('nonveg', 'Non-vegetarian')]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE,
                              related_name='custom_foods', help_text='empty = built-in food')
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=10, choices=ROLES)
    diet = models.CharField(max_length=10, choices=DIETS)
    allergens = models.CharField(max_length=100, blank=True, help_text='comma separated')
    kcal = models.FloatField(help_text='per 100 g')
    protein = models.FloatField()
    carbs = models.FloatField()
    fat = models.FloatField()
    fiber = models.FloatField(default=0)
    serving = models.PositiveSmallIntegerField(help_text='typical serving in grams')
    meals = models.CharField(max_length=4, blank=True, help_text='b=breakfast l=lunch d=dinner s=snack')

    class Meta:
        ordering = ['role', 'name']
        constraints = [models.UniqueConstraint(fields=['owner', 'name'], name='unique_food_per_owner')]

    def __str__(self):
        return self.name

    @property
    def allergen_set(self):
        return {a for a in self.allergens.split(',') if a}


DIET_CHOICES = Food.DIETS
ALLERGY_CHOICES = [('gluten', 'Gluten'), ('dairy', 'Dairy'), ('egg', 'Egg'), ('peanut', 'Peanuts'),
                   ('nuts', 'Tree nuts'), ('soy', 'Soy'), ('fish', 'Fish'), ('shellfish', 'Shellfish')]


class Plan(models.Model):
    SEX = [('male', 'Male'), ('female', 'Female')]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='plans')
    name = models.CharField(max_length=100, default='My plan')
    sex = models.CharField(max_length=6, choices=SEX)
    age = models.PositiveSmallIntegerField()
    height_cm = models.PositiveSmallIntegerField()
    weight_kg = models.PositiveSmallIntegerField()
    activity = models.CharField(max_length=10, choices=[(k, v[0]) for k, v in ACTIVITY.items()])
    goal = models.CharField(max_length=10, choices=[(k, v[0]) for k, v in GOALS.items()])
    diet = models.CharField(max_length=10, choices=DIET_CHOICES, default='nonveg')
    allergies = models.CharField(max_length=100, blank=True)
    bmr = models.PositiveIntegerField(editable=False)
    tdee = models.PositiveIntegerField(editable=False)
    calories = models.PositiveIntegerField(editable=False)
    protein_g = models.PositiveIntegerField(editable=False)
    carbs_g = models.PositiveIntegerField(editable=False)
    fat_g = models.PositiveIntegerField(editable=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} ({self.user})'

    @property
    def at_calorie_floor(self):
        return self.goal == 'lose' and self.calories <= min_calories(self.sex)

    @property
    def allergy_list(self):
        return [a for a in self.allergies.split(',') if a]


class FoodLog(models.Model):
    MEALS = [('breakfast', 'Breakfast'), ('lunch', 'Lunch'), ('dinner', 'Dinner'), ('snack', 'Snack')]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='food_logs')
    food = models.ForeignKey(Food, on_delete=models.PROTECT, related_name='logs')
    date = models.DateField(db_index=True)
    meal = models.CharField(max_length=10, choices=MEALS)
    grams = models.PositiveIntegerField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'created']

    def _scaled(self, per100):
        return per100 * self.grams / 100

    @property
    def kcal(self):
        return self._scaled(self.food.kcal)

    @property
    def protein(self):
        return self._scaled(self.food.protein)

    @property
    def carbs(self):
        return self._scaled(self.food.carbs)

    @property
    def fat(self):
        return self._scaled(self.food.fat)

    @property
    def fiber(self):
        return self._scaled(self.food.fiber)

    def __str__(self):
        return f'{self.user} {self.date} {self.food} {self.grams}g'
