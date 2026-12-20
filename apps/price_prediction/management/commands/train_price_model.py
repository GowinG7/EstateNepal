import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from django.core.management.base import BaseCommand
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


class Command(BaseCommand):
    help = 'Train a clearly labeled synthetic demonstration property price model.'

    def handle(self, *args, **options):
        rng = np.random.default_rng(2026)
        districts = ['Kathmandu', 'Lalitpur', 'Bhaktapur', 'Pokhara', 'Chitwan']
        property_types = ['house', 'land', 'apartment', 'commercial', 'room']
        conditions = ['excellent', 'good', 'fair', 'needs renovation']

        rows = []
        district_base = {'Kathmandu': 9000000, 'Lalitpur': 7500000, 'Bhaktapur': 6200000, 'Pokhara': 4800000, 'Chitwan': 3500000}
        type_factor = {'house': 1.25, 'land': 0.85, 'apartment': 1.1, 'commercial': 1.4, 'room': 0.45}
        condition_factor = {'excellent': 1.15, 'good': 1.0, 'fair': 0.82, 'needs renovation': 0.65}

        for _ in range(600):
            district = rng.choice(districts)
            property_type = rng.choice(property_types)
            condition = rng.choice(conditions)
            land_area = float(rng.uniform(400, 8000))
            building_area = float(rng.uniform(0, 5000))
            bedrooms = int(rng.integers(0, 7))
            price = (
                district_base[district]
                + land_area * rng.uniform(1800, 2600)
                + building_area * rng.uniform(900, 1400)
                + bedrooms * rng.uniform(350000, 500000)
            ) * type_factor[property_type] * condition_factor[condition]
            price *= rng.uniform(0.9, 1.1)
            rows.append({
                'district': district,
                'land_area': land_area,
                'building_area': building_area,
                'property_type': property_type,
                'bedrooms': bedrooms,
                'condition': condition,
                'price': round(max(100000, price), 2),
            })

        frame = pd.DataFrame(rows)
        dataset_path = Path('ml_models') / 'synthetic_demo_dataset.csv'
        dataset_path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(dataset_path, index=False)

        features = ['district', 'land_area', 'building_area', 'property_type', 'bedrooms', 'condition']
        X = frame[features]
        y = frame['price']
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=2026)

        categorical = ['district', 'property_type', 'condition']
        numeric = ['land_area', 'building_area', 'bedrooms']
        transformer = ColumnTransformer([
            ('categorical', OneHotEncoder(handle_unknown='ignore'), categorical),
            ('numeric', 'passthrough', numeric),
        ])
        model = Pipeline([
            ('transformer', transformer),
            ('regressor', LinearRegression()),
        ])
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)

        metrics = {
            'dataset': 'synthetic_demonstration_data',
            'dataset_disclaimer': 'Not actual Nepalese market prices',
            'rows': len(frame),
            'MAE': round(float(mean_absolute_error(y_test, predictions)), 2),
            'MSE': round(float(mean_squared_error(y_test, predictions)), 2),
            'RMSE': round(float(mean_squared_error(y_test, predictions) ** 0.5), 2),
            'R2': round(float(r2_score(y_test, predictions)), 4),
        }
        model_path = dataset_path.parent / 'estate_price_model.joblib'
        metrics_path = dataset_path.parent / 'estate_price_metrics.json'
        joblib.dump(model, model_path)
        metrics_path.write_text(json.dumps(metrics, indent=2), encoding='utf-8')

        self.stdout.write(self.style.SUCCESS(
            f"Trained synthetic model: MAE={metrics['MAE']}, RMSE={metrics['RMSE']}, R2={metrics['R2']}"
        ))
