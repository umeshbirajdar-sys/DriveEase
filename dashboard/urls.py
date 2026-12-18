
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),

    path(
        'bookings/',
        views.booking_management,
        name='booking_management'
    ),

    path(
        'booking/<int:booking_id>/update/',
        views.update_booking_status,
        name='update_booking_status'
    ),

    path('cars/', views.car_management, name='car_management'),
    path('cars/add/', views.add_car, name='add_car'),
    path('cars/edit/<int:car_id>/', views.edit_car, name='edit_car'),
    path('cars/delete/<int:car_id>/', views.delete_car, name='delete_car'),
    path('customers/', views.customer_management, name='customer_management'),
    path(
    'customers/<int:customer_id>/bookings/',
    views.customer_booking_history,
    name='customer_booking_history'
),
]
