from django.conf import settings
from django.db import models

from .calculator import ACTIVITY, GOALS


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
