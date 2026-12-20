from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.accounts.models import User
from apps.properties.models import Property


def index(request):
    from apps.featured_listings.services import rank_featured_properties
    featured = rank_featured_properties(limit=6)
    latest = Property.objects.filter(
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    ).select_related('owner').prefetch_related('images')[:8]
    return render(request, 'dashboards/home.html', {'featured': featured, 'latest': latest})


@login_required
def customer(request):
    if request.user.role != User.Role.CUSTOMER:
        return redirect('dashboards:index')
    return render(request, 'dashboards/customer.html')


@login_required
def owner(request):
    if not request.user.is_property_partner:
        messages.error(request, 'You do not have owner or agent permissions.')
        return redirect('dashboards:index')
    properties = Property.objects.filter(owner=request.user).prefetch_related('images')
    return render(request, 'dashboards/owner.html', {'properties': properties})
