from django import forms

from .models import Reservation


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ('notes',)
        widgets = {'notes': forms.Textarea(attrs={'rows': 4})}
