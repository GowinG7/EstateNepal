from django import forms

from .models import Property


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = (
            'title', 'description', 'property_type', 'listing_type', 'price',
            'location', 'latitude', 'longitude', 'district', 'municipality', 'ward', 'land_area',
            'building_area', 'bedrooms', 'bathrooms', 'parking', 'amenities',
            'condition', 'availability',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'amenities': forms.CheckboxSelectMultiple(),
            'latitude': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. 27.7172'}),
            'longitude': forms.NumberInput(attrs={'step': '0.000001', 'placeholder': 'e.g. 85.3240'}),
        }

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('Price must be greater than zero.')
        return price

    def clean(self):
        cleaned_data = super().clean()
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        if (latitude is None) != (longitude is None):
            raise forms.ValidationError('Enter both latitude and longitude, or leave both blank.')
        return cleaned_data
