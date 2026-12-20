from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.accounts.models import User

from .models import RecommendationPreference
from .services import recommend_properties


@login_required
def recommendations(request):
    preference, _ = RecommendationPreference.objects.get_or_create(customer=request.user)
    if request.method == 'POST':
        preference.preferred_district = request.POST.get('preferred_district', '').strip()
        preference.preferred_property_type = request.POST.get('preferred_property_type', '').strip()
        preference.preferred_listing_type = request.POST.get('preferred_listing_type', '').strip()
        preference.min_price = request.POST.get('min_price') or None
        preference.max_price = request.POST.get('max_price') or None
        preference.min_land_area = request.POST.get('min_land_area') or None
        preference.bedrooms = request.POST.get('bedrooms') or None
        preference.parking_required = request.POST.get('parking_required') == 'on'
        preference.save()
        messages.success(request, 'Recommendation preferences updated.')
        return redirect('recommendations:list')

    ranked = recommend_properties(preference)
    return render(
        request,
        'recommendations/list.html',
        {'preference': preference, 'ranked': ranked},
    )
