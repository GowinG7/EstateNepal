import math
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import urlencode

from .forms import PropertyForm
from .models import Property, PropertyDocument, PropertyImage


def property_list(request):
    properties = Property.objects.filter(
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    ).select_related('owner').prefetch_related('images', 'amenities')

    query = request.GET.get('q', '').strip()
    listing_type = request.GET.get('listing_type', '')
    property_type = request.GET.get('property_type', '')
    district = request.GET.get('district', '').strip()
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    bedrooms = request.GET.get('bedrooms')
    sort = request.GET.get('sort', 'newest')
    latitude_input = request.GET.get('latitude', '').strip()
    longitude_input = request.GET.get('longitude', '').strip()
    radius_input = request.GET.get('radius_km', '10').strip()
    coordinates = None
    radius_km = 10.0
    distance_by_id = {}

    if query:
        properties = properties.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(location__icontains=query)
            | Q(district__icontains=query)
            | Q(municipality__icontains=query)
        )
    if listing_type:
        properties = properties.filter(listing_type=listing_type)
    if property_type:
        properties = properties.filter(property_type=property_type)
    if district:
        properties = properties.filter(district__icontains=district)
    if min_price:
        properties = properties.filter(price__gte=min_price)
    if max_price:
        properties = properties.filter(price__lte=max_price)
    if bedrooms:
        properties = properties.filter(bedrooms__gte=bedrooms)

    if latitude_input or longitude_input:
        try:
            if not latitude_input or not longitude_input:
                raise ValueError('Enter both coordinates to search by location.')
            latitude = float(Decimal(latitude_input))
            longitude = float(Decimal(longitude_input))
            radius_km = float(Decimal(radius_input))
            if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
                raise ValueError('Latitude must be from -90 to 90 and longitude from -180 to 180.')
            if not 0.1 <= radius_km <= 100:
                raise ValueError('Search radius must be between 0.1 and 100 km.')
            coordinates = (latitude, longitude)
        except (InvalidOperation, ValueError):
            messages.error(
                request,
                'Enter valid coordinates and a radius from 0.1 to 100 km.',
            )
            coordinates = None

    if coordinates is not None:
        latitude, longitude = coordinates
        latitude_delta = radius_km / 110.574
        lower_latitude = max(-90, latitude - latitude_delta)
        upper_latitude = min(90, latitude + latitude_delta)
        properties = properties.filter(
            latitude__isnull=False,
            longitude__isnull=False,
            latitude__gte=lower_latitude,
            latitude__lte=upper_latitude,
        )

        cosine = math.cos(math.radians(latitude))
        if abs(cosine) > 1e-8:
            longitude_delta = min(180, radius_km / (111.320 * abs(cosine)))
            lower_longitude = longitude - longitude_delta
            upper_longitude = longitude + longitude_delta
            if lower_longitude < -180:
                properties = properties.filter(
                    Q(longitude__gte=lower_longitude + 360)
                    | Q(longitude__lte=upper_longitude)
                )
            elif upper_longitude > 180:
                properties = properties.filter(
                    Q(longitude__gte=lower_longitude)
                    | Q(longitude__lte=upper_longitude - 360)
                )
            else:
                properties = properties.filter(
                    longitude__gte=lower_longitude,
                    longitude__lte=upper_longitude,
                )

        nearby = []
        for property in properties:
            property_latitude = math.radians(float(property.latitude))
            property_longitude = math.radians(float(property.longitude))
            origin_latitude = math.radians(latitude)
            origin_longitude = math.radians(longitude)
            delta_latitude = property_latitude - origin_latitude
            delta_longitude = property_longitude - origin_longitude
            haversine = (
                math.sin(delta_latitude / 2) ** 2
                + math.cos(origin_latitude)
                * math.cos(property_latitude)
                * math.sin(delta_longitude / 2) ** 2
            )
            distance_km = 6371.0088 * 2 * math.asin(math.sqrt(min(1, haversine)))
            if distance_km <= radius_km:
                distance_by_id[property.pk] = distance_km
                nearby.append(property)
        properties = sorted(nearby, key=lambda property: distance_by_id[property.pk])
        for property in properties:
            property.distance_km = distance_by_id[property.pk]
    else:
        properties = properties.order_by({
            'price_low': 'price',
            'price_high': '-price',
            'oldest': 'created_at',
            'newest': '-created_at',
        }.get(sort, '-created_at'))

    page = Paginator(properties, 12).get_page(request.GET.get('page'))
    pagination_params = request.GET.copy()
    pagination_params.pop('page', None)
    return render(
        request,
        'properties/list.html',
        {
            'page': page,
            'properties': page.object_list,
            'pagination_query': urlencode(pagination_params, doseq=True),
            'coordinates_active': coordinates is not None,
        },
    )


def property_detail(request, public_id):
    property = get_object_or_404(
        Property.objects.select_related('owner').prefetch_related('images', 'documents', 'amenities'),
        public_id=public_id,
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    )
    return render(request, 'properties/detail.html', {'property': property})


@login_required
def property_create(request):
    if not request.user.is_property_partner:
        messages.error(request, 'Only owners and agents can create property listings.')
        return redirect('dashboards:index')
    form = PropertyForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        property = form.save(commit=False)
        property.owner = request.user
        property.approval_status = Property.ApprovalStatus.PENDING
        property.save()
        form.save_m2m()

        for index, image in enumerate(request.FILES.getlist('images')):
            PropertyImage.objects.create(
                property=property,
                image=image,
                alt_text=f"{property.title} image {index + 1}",
                is_primary=index == 0,
            )

        for index, document in enumerate(request.FILES.getlist('documents')):
            PropertyDocument.objects.create(
                property=property,
                title=f"{property.title} supporting document {index + 1}",
                document=document,
            )

        messages.success(request, 'Property submitted successfully and is awaiting administrative review.')
        return redirect('dashboards:owner')
    return render(request, 'properties/form.html', {'form': form, 'mode': 'Create'})


@login_required
def property_edit(request, public_id):
    if not request.user.is_property_partner:
        messages.error(request, 'Only owners and agents can edit property listings.')
        return redirect('dashboards:index')
    property = get_object_or_404(Property, public_id=public_id, owner=request.user)
    form = PropertyForm(request.POST or None, instance=property)
    if request.method == 'POST' and form.is_valid():
        property = form.save(commit=False)
        if property.approval_status == Property.ApprovalStatus.APPROVED:
            property.approval_status = Property.ApprovalStatus.PENDING
            property.rejection_reason = ''
        property.save()
        form.save_m2m()
        for index, image in enumerate(request.FILES.getlist('images')):
            PropertyImage.objects.create(
                property=property,
                image=image,
                alt_text=f"{property.title} image {index + 1}",
                is_primary=not property.images.filter(is_primary=True).exists() and index == 0,
            )
        for index, document in enumerate(request.FILES.getlist('documents')):
            PropertyDocument.objects.create(
                property=property,
                title=f"{property.title} supporting document {index + 1}",
                document=document,
            )
        messages.success(request, 'Property updated successfully.')
        return redirect('dashboards:owner')
    return render(request, 'properties/form.html', {'form': form, 'mode': 'Edit', 'property': property})
