"""
ML model to predict restaurant confidence scores:
- confidence_success: P(successful delivery)
- confidence_on_time: P(delivered within promised ETA)
"""
import json
import math
import os
from pathlib import Path
from typing import Tuple, Optional

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

from app import database
from app.geo import haversine


MODEL_PATH = Path(os.environ.get("MODEL_PATH", "data/confidence_model.joblib"))
ENCODER_PATH = Path(os.environ.get("ENCODER_PATH", "data/restaurant_encoder.npy"))


def _extract_features(orders: list) -> Tuple[np.ndarray, np.ndarray, np.ndarray, LabelEncoder]:
    """Extract features and labels from completed orders."""
    restaurant_encoder = LabelEncoder()
    rest_ids = [o["restaurant_id"] for o in orders]
    restaurant_encoder.fit(rest_ids)

    X = []
    y_success = []
    y_ontime = []

    for o in orders:
        items = json.loads(o["items_json"]) if isinstance(o["items_json"], str) else o["items_json"]
        num_items = sum(it.get("quantity", 1) for it in items)
        dist = haversine(
            o["rest_lat"], o["rest_lng"],
            o["customer_lat"], o["customer_lng"],
        )
        created = o.get("created_at") or ""
        hour = 12
        if created:
            try:
                from datetime import datetime
                s = str(created)[:19]
                dt = datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
                hour = dt.hour
            except Exception:
                pass

        rest_enc = restaurant_encoder.transform([o["restaurant_id"]])[0]
        X.append([rest_enc, o["eta_minutes"], num_items, dist, hour])
        y_success.append(o["delivery_success"])
        if o["delivery_success"] == 1 and o.get("actual_delivery_minutes") is not None:
            y_ontime.append(1 if o["actual_delivery_minutes"] <= o["eta_minutes"] else 0)
        else:
            y_ontime.append(0)  # failed = not on time

    return (
        np.array(X, dtype=float),
        np.array(y_success, dtype=int),
        np.array(y_ontime, dtype=int),
        restaurant_encoder,
    )


def train_model() -> bool:
    """Train RandomForest classifiers for success and on-time prediction."""
    orders = database.get_all_completed_orders_for_ml()
    if len(orders) < 20:
        return False

    X, y_success, y_ontime, rest_encoder = _extract_features(orders)

    model_success = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=42)
    model_success.fit(X, y_success)

    model_ontime = RandomForestClassifier(n_estimators=50, max_depth=6, random_state=42)
    model_ontime.fit(X, y_ontime)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    import joblib
    joblib.dump(
        {"success": model_success, "ontime": model_ontime, "encoder": rest_encoder},
        MODEL_PATH,
    )
    return True


def predict_confidence(
    restaurant_id: str,
    promised_eta: int,
    num_items: int,
    rest_lat: float,
    rest_lng: float,
    cust_lat: float,
    cust_lng: float,
    hour: int = 12,
) -> Tuple[float, float]:
    """
    Predict confidence_success and confidence_on_time (0-1).
    Falls back to restaurant efficiency rates if model not trained.
    """
    try:
        import joblib
        data = joblib.load(MODEL_PATH)
        model_success = data["success"]
        model_ontime = data["ontime"]
        encoder = data["encoder"]
    except Exception:
        return _fallback_confidence(restaurant_id)

    try:
        rest_enc = encoder.transform([restaurant_id])[0]
    except ValueError:
        return 0.85, 0.80  # Unknown restaurant defaults

    dist = haversine(rest_lat, rest_lng, cust_lat, cust_lng)
    X = np.array([[rest_enc, promised_eta, num_items, dist, hour]], dtype=float)

    prob_success = model_success.predict_proba(X)[0][1]
    prob_ontime = model_ontime.predict_proba(X)[0][1]

    return round(float(prob_success), 4), round(float(prob_ontime), 4)


def _fallback_confidence(restaurant_id: str) -> Tuple[float, float]:
    """Use restaurant efficiency when no ML model available."""
    eff = database.get_restaurant_efficiency(restaurant_id)
    if eff and eff["total_orders"] >= 5:
        return eff["success_rate"], eff["on_time_rate"]
    return 0.85, 0.80  # Default for new restaurants
