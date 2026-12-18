
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from datetime import date

from cars.models import Car
from .models import Booking


@login_required(login_url='login')
def create_booking(request, car_id):

    car = get_object_or_404(
        Car,
        id=car_id,
        status='Available'
    )

    if request.method == 'POST':

        pickup_date = request.POST.get('pickup_date')
        return_date = request.POST.get('return_date')
        pickup_location = request.POST.get('pickup_location')

        try:
            pickup = date.fromisoformat(pickup_date)
            returning = date.fromisoformat(return_date)
        except (ValueError, TypeError):
            messages.error(request, 'Please enter valid dates.')
            return redirect('create_booking', car_id=car.id)

        if pickup < timezone.localdate():
            messages.error(request, 'Pickup date cannot be in the past.')
            return redirect('create_booking', car_id=car.id)

        if returning <= pickup:
            messages.error(
                request,
                'Return date must be after pickup date.'
            )
            return redirect('create_booking', car_id=car.id)

        overlapping = Booking.objects.filter(
            car=car,
            status__in=['Pending', 'Confirmed'],
            pickup_date__lt=returning,
            return_date__gt=pickup
        ).exists()

        if overlapping:
            messages.error(
                request,
                'Sorry! This car is already booked for these dates.'
            )
            return redirect('create_booking', car_id=car.id)

        total_days = (returning - pickup).days
        total_price = total_days * car.price_per_day

        booking = Booking.objects.create(
            customer=request.user,
            car=car,
            pickup_date=pickup,
            return_date=returning,
            pickup_location=pickup_location,
            total_days=total_days,
            total_price=total_price,
            status='Pending'
        )

        return render(request, 'bookings/booking_success.html', {
            'booking': booking
        })

    return render(request, 'bookings/booking_form.html', {
        'car': car,
        'today': timezone.localdate().isoformat()
    })


@login_required(login_url='login')
def my_bookings(request):

    bookings = Booking.objects.filter(
        customer=request.user
    ).select_related('car').order_by('-created_at')

    return render(request, 'bookings/my_bookings.html', {
        'bookings': bookings
    })


@login_required(login_url='login')
def cancel_booking(request, booking_id):

    if request.method == 'POST':

        booking = get_object_or_404(
            Booking,
            id=booking_id,
            customer=request.user
        )

        if booking.status == 'Pending':
            booking.status = 'Cancelled'
            booking.save()
            messages.success(request, 'Booking cancelled successfully.')
        else:
            messages.error(
                request,
                'Only pending bookings can be cancelled here.'
            )

    return redirect('my_bookings')
