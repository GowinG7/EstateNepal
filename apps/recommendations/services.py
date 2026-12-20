from decimal import Decimal

from apps.properties.models import Property


def recommend_properties(preference, limit=12):
    properties = Property.objects.filter(
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    ).select_related('owner').prefetch_related('amenities', 'images')

    ranked = []
    for property in properties:
        score = 0.0
        reasons = []

        if preference.preferred_district and property.district.lower() == preference.preferred_district.lower():
            score += 30
            reasons.append('matches your preferred district')
        if preference.preferred_property_type and property.property_type == preference.preferred_property_type:
            score += 20
            reasons.append('matches your property type')
        if preference.preferred_listing_type and property.listing_type == preference.preferred_listing_type:
            score += 15
            reasons.append('matches sale/rent preference')
        if preference.min_price is not None and property.price >= preference.min_price:
            score += 5
        if preference.max_price is not None and property.price <= preference.max_price:
            score += 20
            reasons.append('is within your budget')
        elif preference.max_price is not None:
            continue
        if preference.bedrooms is not None:
            difference = abs(property.bedrooms - preference.bedrooms)
            score += max(0, 10 - (difference * 5))
            if difference == 0:
                reasons.append('has your preferred bedroom count')
        if preference.min_land_area is not None and property.land_area >= preference.min_land_area:
            score += 10
            reasons.append('meets your land-area requirement')
        if preference.parking_required and property.parking:
            score += 5
            reasons.append('includes parking')

        if score > 0:
            ranked.append((score, reasons, property))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[:limit]
