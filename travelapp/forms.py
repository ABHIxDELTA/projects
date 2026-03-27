from django import forms
from .models import travelregistration


class CustomerRegistrationForm(forms.ModelForm):
    class Meta:
        model = travelregistration
        fields = '__all__'
    