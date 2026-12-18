
from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from datetime import date

from .models import Car
from bookings.models import Booking


def car_list(request):

    cars = Car.objects.filter(status='Available')

    search = request.GET.get('search', '').strip()
    pickup_date = request.GET.get('pickup_date', '')
    return_date = request.GET.get('return_date', '')

    error = None

    if search:
        cars = cars.filter(
            name__icontains=search
        ) | cars.filter(
            brand__icontains=search
        )

    # Date-based availability checking
    if pickup_date or return_date:

        try:
            if not pickup_date or not return_date:
                error = 'Please select both pickup and return dates.'

            else:
                pickup = date.fromisoformat(pickup_date)
                returning = date.fromisoformat(return_date)

                if pickup < timezone.localdate():
                    error = 'Pickup date cannot be in the past.'

                elif returning <= pickup:
                    error = 'Return date must be after pickup date.'

                else:
                    booked_car_ids = Booking.objects.filter(
                        status__in=['Pending', 'Confirmed'],
                        pickup_date__lt=returning,
                        return_date__gt=pickup
                    ).values_list('car_id', flat=True)

                    cars = cars.exclude(id__in=booked_car_ids)

        except (ValueError, TypeError):
            error = 'Please select valid pickup and return dates.'

    # Hide cars when search dates are invalid
    if error:
        cars = Car.objects.none()

    return render(request, 'cars/car_list.html', {
        'cars': cars,
        'search': search,
        'pickup_date': pickup_date,
        'return_date': return_date,
        'error': error,
        'today': timezone.localdate().isoformat(),
    })


def car_detail(request, pk):

    car = get_object_or_404(
        Car,
        pk=pk,
        status='Available'
    )

    return render(request, 'cars/car_detail.html', {
        'car': car,
    })
