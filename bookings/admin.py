
from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        'customer',
        'car',
        'pickup_date',
        'return_date',
        'total_price',
        'status',
    )

    list_filter = ('status', 'pickup_date')

    search_fields = (
        'customer__username',
        'car__name',
    )

    list_editable = ('status',)
