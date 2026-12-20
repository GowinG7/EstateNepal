from django.shortcuts import render

from .services import METRICS_PATH, predict_price


def price_estimator(request):
    estimate = None
    error = None
    metrics = None
    if METRICS_PATH.exists():
        import json
        metrics = json.loads(METRICS_PATH.read_text(encoding='utf-8'))

    attributes = {
        'district': request.POST.get('district', '') if request.method == 'POST' else '',
        'land_area': request.POST.get('land_area', '') if request.method == 'POST' else '',
        'building_area': request.POST.get('building_area', '') if request.method == 'POST' else '',
        'property_type': request.POST.get('property_type', '') if request.method == 'POST' else '',
        'bedrooms': request.POST.get('bedrooms', '') if request.method == 'POST' else '',
        'condition': request.POST.get('condition', '') if request.method == 'POST' else '',
    }
    if request.method == 'POST':
        try:
            estimate = predict_price(attributes)
        except (ValueError, FileNotFoundError) as exc:
            error = str(exc)
    return render(
        request,
        'price_prediction/estimate.html',
        {'estimate': estimate, 'error': error, 'metrics': metrics, 'attributes': attributes},
    )
