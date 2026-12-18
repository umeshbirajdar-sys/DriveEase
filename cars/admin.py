
from django.contrib import admin
from .models import Car, CarCategory


@admin.register(CarCategory)
class CarCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'brand',
        'category',
        'price_per_day',
        'status',
    )

    list_filter = (
        'category',
        'fuel_type',
        'transmission',
        'status',
    )

    search_fields = (
        'name',
        'brand',
        'registration_number',
    )
