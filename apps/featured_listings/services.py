from datetime import timedelta

from django.conf import settings
from django.db.models import Count
from django.utils import timezone

from apps.properties.models import Property


def rank_featured_properties(limit=12):
    weights = getattr(
        settings,
        'FEATURED_RANKING_WEIGHTS',
        {'featured': 50, 'relevance': 30, 'recency': 15, 'interest': 5},
    )
    now = timezone.now()
    properties = Property.objects.filter(
        approval_status=Property.ApprovalStatus.APPROVED,
        availability=Property.Availability.AVAILABLE,
    ).annotate(
        inquiry_count=Count('inquiries', distinct=True),
        reservation_count=Count('reservations', distinct=True),
        viewing_count=Count('viewing_requests', distinct=True),
    )

    ranked = []
    for property in properties:
        age_days = max(0, (now - property.created_at).days)
        recency_score = max(0, 1 - (age_days / 365))
        interest = (
            property.inquiry_count
            + property.reservation_count
            + property.viewing_count
        )
        interest_score = min(1, interest / 20)
        total = (
            weights['featured'] * (1 if property.is_featured else 0)
            + weights['relevance'] * 0.5
            + weights['recency'] * recency_score
            + weights['interest'] * interest_score
        )
        ranked.append((total, property))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [property for _, property in ranked[:limit]]
