from django.contrib import admin

from .models import Food, FoodLog, Plan


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'diet', 'kcal', 'protein', 'carbs', 'fat', 'owner')
    list_filter = ('role', 'diet')
    search_fields = ('name',)


@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'meal', 'food', 'grams')
    list_filter = ('meal', 'date')


admin.site.register(Plan)
