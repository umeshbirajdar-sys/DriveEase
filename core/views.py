
from django.shortcuts import render
from cars.models import Car


def home(request):
    featured_cars = Car.objects.filter(
        status='Available'
    ).select_related(
        'category'
    ).order_by('-created_at')[:5]

    return render(request, 'home.html', {
        'featured_cars': featured_cars
    })
