from django import forms
from .models import Car


class CarForm(forms.ModelForm):

    class Meta:
        model = Car
        fields = [
            'name',
            'brand',
            'category',
            'registration_number',
            'image',
            'fuel_type',
            'transmission',
            'seats',
            'price_per_day',
            'status',
            'description',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'brand': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'registration_number': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'fuel_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'transmission': forms.Select(attrs={
                'class': 'form-select'
            }),
            'seats': forms.NumberInput(attrs={
                'class': 'form-control'
            }),
            'price_per_day': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),
        }