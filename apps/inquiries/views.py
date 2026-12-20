from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.accounts.models import User
from apps.properties.models import Property

from .models import Inquiry, InquiryResponse, ViewingRequest


@login_required
def inquiry_create(request, public_id):
    property = get_object_or_404(
        Property,
        public_id=public_id,
        approval_status=Property.ApprovalStatus.APPROVED,
    )
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        if not message:
            messages.error(request, 'Inquiry message is required.')
        else:
            Inquiry.objects.create(customer=request.user, property=property, message=message)
            messages.success(request, 'Your inquiry has been submitted.')
            return redirect('properties:detail', public_id=property.public_id)
    return render(request, 'inquiries/create.html', {'property': property})


@login_required
def inquiry_list(request):
    if request.user.is_property_partner:
        inquiries = Inquiry.objects.filter(property__owner=request.user).select_related('property', 'customer')
    else:
        inquiries = Inquiry.objects.filter(customer=request.user).select_related('property')
    return render(request, 'inquiries/list.html', {'inquiries': inquiries})


@login_required
def inquiry_response(request, inquiry_id):
    inquiry = get_object_or_404(Inquiry.objects.select_related('property'), pk=inquiry_id)
    if not (request.user.is_administrator or inquiry.property.owner_id == request.user.id):
        messages.error(request, 'You cannot respond to this inquiry.')
        return redirect('inquiries:list')
    if request.method == 'POST':
        response_text = request.POST.get('response', '').strip()
        if not response_text:
            messages.error(request, 'Response is required.')
        else:
            InquiryResponse.objects.update_or_create(
                inquiry=inquiry,
                defaults={'responder': request.user, 'response': response_text},
            )
            inquiry.status = Inquiry.Status.RESPONDED
            inquiry.save(update_fields=['status', 'updated_at'])
            messages.success(request, 'Inquiry response saved.')
            return redirect('inquiries:list')
    return render(request, 'inquiries/respond.html', {'inquiry': inquiry})


@login_required
def viewing_create(request, public_id):
    property = get_object_or_404(
        Property,
        public_id=public_id,
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    )
    if request.method == 'POST':
        requested_date = request.POST.get('requested_date')
        requested_time = request.POST.get('requested_time')
        if not requested_date or not requested_time:
            messages.error(request, 'Requested date and time are required.')
        else:
            ViewingRequest.objects.create(
                customer=request.user,
                property=property,
                requested_date=requested_date,
                requested_time=requested_time,
                notes=request.POST.get('notes', '').strip(),
            )
            messages.success(request, 'Viewing request submitted.')
            return redirect('inquiries:viewings')
    return render(request, 'inquiries/viewing_create.html', {'property': property})


@login_required
def viewing_list(request):
    if request.user.is_property_partner:
        viewings = ViewingRequest.objects.filter(property__owner=request.user).select_related('property', 'customer')
    elif request.user.is_administrator:
        viewings = ViewingRequest.objects.all().select_related('property', 'customer')
    else:
        viewings = ViewingRequest.objects.filter(customer=request.user).select_related('property')
    return render(request, 'inquiries/viewings.html', {'viewings': viewings})
