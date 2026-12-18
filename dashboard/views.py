
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User

from cars.models import Car
from cars.forms import CarForm
from bookings.models import Booking


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@staff_member_required(login_url='/admin/login/')
def dashboard_home(request):

    total_cars = Car.objects.count()

    available_cars = Car.objects.filter(
        status='Available'
    ).count()

    maintenance_cars = Car.objects.filter(
        status='Maintenance'
    ).count()

    total_bookings = Booking.objects.count()

    pending_bookings = Booking.objects.filter(
        status='Pending'
    ).count()

    confirmed_bookings = Booking.objects.filter(
        status='Confirmed'
    ).count()

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    revenue = Booking.objects.filter(
        status__in=['Confirmed', 'Completed']
    ).aggregate(
        total=Sum('total_price')
    )['total'] or 0

    recent_bookings = Booking.objects.select_related(
        'customer', 'car'
    ).order_by('-created_at')[:5]

    # MONTHLY BOOKING DATA

    monthly_bookings = (
        Booking.objects
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    # MONTHLY REVENUE DATA

    monthly_revenue = (
        Booking.objects
        .filter(status__in=['Confirmed', 'Completed'])
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('total_price'))
        .order_by('month')
    )

    # CHART LABELS

    monthly_labels = [
        item['month'].strftime('%b %Y')
        for item in monthly_bookings
    ]

    # BOOKING CHART VALUES

    booking_totals = [
        item['total']
        for item in monthly_bookings
    ]

    # REVENUE CHART VALUES

    revenue_totals = [
        float(item['total'])
        for item in monthly_revenue
    ]

    context = {
        'total_cars': total_cars,
        'available_cars': available_cars,
        'maintenance_cars': maintenance_cars,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'total_customers': total_customers,
        'revenue': revenue,
        'recent_bookings': recent_bookings,
        'monthly_bookings': monthly_bookings,

        # CHART DATA
        'monthly_labels': monthly_labels,
        'booking_totals': booking_totals,
        'revenue_totals': revenue_totals,
    }

    return render(
        request,
        'dashboard/dashboard_home.html',
        context
    )


# ==========================================
# BOOKING MANAGEMENT
# ==========================================

@staff_member_required(login_url='/admin/login/')
def booking_management(request):

    bookings = Booking.objects.select_related(
        'customer', 'car'
    ).order_by('-created_at')

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', '')

    if search:
        bookings = bookings.filter(
            Q(customer__username__icontains=search) |
            Q(car__name__icontains=search) |
            Q(car__brand__icontains=search)
        )

    valid_statuses = [
        'Pending',
        'Confirmed',
        'Rejected',
        'Cancelled',
        'Completed'
    ]

    if status in valid_statuses:
        bookings = bookings.filter(status=status)

    return render(
        request,
        'dashboard/booking_management.html',
        {
            'bookings': bookings,
            'search': search,
            'selected_status': status,
        }
    )


# ==========================================
# UPDATE BOOKING STATUS
# ==========================================

@staff_member_required(login_url='/admin/login/')
@require_POST
def update_booking_status(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id
    )

    new_status = request.POST.get('status')

    allowed_statuses = [
        'Confirmed',
        'Rejected',
        'Completed'
    ]

    if new_status not in allowed_statuses:
        messages.error(request, 'Invalid booking status.')
        return redirect('booking_management')

    if booking.status != 'Pending' and new_status != 'Completed':
        messages.error(
            request,
            'Only pending bookings can be approved or rejected.'
        )
        return redirect('booking_management')

    if new_status == 'Confirmed':

        overlapping = Booking.objects.filter(
            car=booking.car,
            status='Confirmed',
            pickup_date__lt=booking.return_date,
            return_date__gt=booking.pickup_date
        ).exclude(
            id=booking.id
        ).exists()

        if overlapping:
            messages.error(
                request,
                'Another confirmed booking overlaps these dates.'
            )
            return redirect('booking_management')

    booking.status = new_status
    booking.save()

    messages.success(
        request,
        f'Booking #{booking.id} updated to {new_status}.'
    )

    return redirect('booking_management')


# ==========================================
# CAR MANAGEMENT
# ==========================================

@staff_member_required(login_url='/admin/login/')
def car_management(request):

    cars = Car.objects.all().order_by('-created_at')

    return render(
        request,
        'dashboard/car_management.html',
        {'cars': cars}
    )


@staff_member_required(login_url='/admin/login/')
def add_car(request):

    if request.method == 'POST':

        form = CarForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Car added successfully!')
            return redirect('car_management')

    else:
        form = CarForm()

    return render(
        request,
        'dashboard/car_form.html',
        {
            'form': form,
            'title': 'Add New Car'
        }
    )


@staff_member_required(login_url='/admin/login/')
def edit_car(request, car_id):

    car = get_object_or_404(Car, id=car_id)

    if request.method == 'POST':

        form = CarForm(
            request.POST,
            request.FILES,
            instance=car
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Car updated successfully!')
            return redirect('car_management')

    else:
        form = CarForm(instance=car)

    return render(
        request,
        'dashboard/car_form.html',
        {
            'form': form,
            'title': 'Edit Car'
        }
    )


@staff_member_required(login_url='/admin/login/')
@require_POST
def delete_car(request, car_id):

    car = get_object_or_404(Car, id=car_id)
    car.delete()

    messages.success(request, 'Car deleted successfully!')

    return redirect('car_management')


# ==========================================
# CUSTOMER MANAGEMENT
# ==========================================

@staff_member_required(login_url='/admin/login/')
def customer_management(request):

    customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).annotate(
        total_bookings=Count('booking')
    ).order_by('-date_joined')

    return render(
        request,
        'dashboard/customer_management.html',
        {'customers': customers}
    )


# ==========================================
# CUSTOMER BOOKING HISTORY
# ==========================================

@staff_member_required(login_url='/admin/login/')
def customer_booking_history(request, customer_id):

    customer = get_object_or_404(
        User,
        id=customer_id,
        is_staff=False,
        is_superuser=False
    )

    bookings = Booking.objects.filter(
        customer=customer
    ).select_related(
        'car'
    ).order_by('-created_at')

    return render(
        request,
        'dashboard/customer_booking_history.html',
        {
            'customer': customer,
            'bookings': bookings
        }
    )
