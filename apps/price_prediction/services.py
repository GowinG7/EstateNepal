import os

import joblib
import numpy as np
import pandas as pd
from django.conf import settings
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


MODEL_PATH = settings.BASE_DIR / 'ml_models' / 'estate_price_model.joblib'
METRICS_PATH = settings.BASE_DIR / 'ml_models' / 'estate_price_metrics.json'


def validate_prediction_input(attributes):
    required = [
        'land_area',
        'building_area',
        'property_type',
        'bedrooms',
        'condition',
        'district',
    ]
    missing = [name for name in required if not attributes.get(name)]
    if missing:
        raise ValueError('Missing required fields: ' + ', '.join(missing))
    if float(attributes['land_area']) <= 0:
        raise ValueError('Land area must be greater than zero.')
    if float(attributes['building_area']) < 0:
        raise ValueError('Building area cannot be negative.')
    if int(attributes['bedrooms']) < 0:
        raise ValueError('Bedrooms cannot be negative.')


def predict_price(attributes):
    validate_prediction_input(attributes)
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            'The demonstration price model has not been trained. Run: python manage.py train_price_model'
        )
    model = joblib.load(MODEL_PATH)
    frame = pd.DataFrame([{
        'district': attributes['district'],
        'land_area': float(attributes['land_area']),
        'building_area': float(attributes['building_area']),
        'property_type': attributes['property_type'],
        'bedrooms': int(attributes['bedrooms']),
        'condition': attributes['condition'],
    }])
    estimate = max(0, float(model.predict(frame)[0]))
    return round(estimate, 2)
