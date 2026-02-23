import math
from datetime import datetime
from typing import Optional

from app import database, cache, geo
from app.models import OrderRequest, ETAResponse, ETABreakdown, RestaurantConfidence

AVG_SPEED_KMH = 25.0
QUEUE_FACTOR_PER_ORD = 0.15
BASE_BUFFER = 3.0
PEAK_BUFFER_EXTRA = 5.0


def get_traffic_multiplier() -> float:
    hour = datetime.now().hour
    if (7 <= hour <= 9) or (17 <= hour <= 19):
        return 1.4
    return 1.0


def get_dynamic_buffer() -> float:
    hour = datetime.now().hour
    if (11 <= hour <= 14) or (18 <= hour <= 21):
        return BASE_BUFFER + PEAK_BUFFER_EXTRA
    return BASE_BUFFER


def get_restaurant(restaurant_id: str, c: cache.InMemoryCache):
    r = c.get_restaurant(restaurant_id)
    if r is not None:
        return r
    r = database.get_restaurant(restaurant_id)
    if r is not None:
        c.set_restaurant(r)
    return r


def calc_prep_time(req: OrderRequest, rest: dict) -> float:
    base_prep = rest["avg_prep_mins"]
    total_items = 0
    complexity_sum = 0.0

    for item in req.items:
        mi = database.get_menu_item(item.menu_item_id)
        if mi is None:
            complexity_sum += 1.0 * item.quantity
        else:
            complexity_sum += mi["complexity"] * item.quantity
        total_items += item.quantity

    item_factor = complexity_sum / total_items if total_items > 0 else 1.0
    queue_factor = 1.0 + float(rest.get("active_orders", 0)) * QUEUE_FACTOR_PER_ORD

    return base_prep * item_factor * queue_factor


def calc_pickup_time(rest: dict, driver: Optional[dict]) -> float:
    if driver is None:
        return 5.0
    dist_km = geo.haversine(rest["lat"], rest["lng"], driver["lat"], driver["lng"])
    traffic = get_traffic_multiplier()
    return (dist_km / AVG_SPEED_KMH) * 60 * traffic


def calc_delivery_time(rest_lat: float, rest_lng: float, cust_lat: float, cust_lng: float) -> float:
    dist_km = geo.haversine(rest_lat, rest_lng, cust_lat, cust_lng)
    traffic = get_traffic_multiplier()
    return (dist_km / AVG_SPEED_KMH) * 60 * traffic


def estimate_eta(req: OrderRequest, c: cache.InMemoryCache) -> ETAResponse:
    rest = get_restaurant(req.restaurant_id, c)
    if rest is None:
        raise ValueError("Restaurant not found")

    prep_time = calc_prep_time(req, rest)
    driver = database.get_nearest_driver(rest["lat"], rest["lng"])
    pickup_time = calc_pickup_time(rest, driver)
    delivery_time = calc_delivery_time(
        rest["lat"], rest["lng"], req.customer_lat, req.customer_lng
    )
    buffer = get_dynamic_buffer()

    total = prep_time + pickup_time + delivery_time + buffer
    estimated = int(math.ceil(total))

    # ML confidence scores
    num_items = sum(i.quantity for i in req.items)
    conf_success, conf_ontime = _get_confidence(
        rest, req, estimated, num_items
    )

    return ETAResponse(
        estimated_minutes=estimated,
        breakdown=ETABreakdown(
            prep_minutes=round(prep_time, 1),
            pickup_minutes=round(pickup_time, 1),
            delivery_minutes=round(delivery_time, 1),
            buffer_minutes=round(buffer, 1),
        ),
        confidence=RestaurantConfidence(
            confidence_success=conf_success,
            confidence_on_time=conf_ontime,
        ),
    )


def _get_confidence(rest: dict, req: OrderRequest, promised_eta: int, num_items: int):
    from app.services.confidence_model import predict_confidence
    return predict_confidence(
        restaurant_id=rest["id"],
        promised_eta=promised_eta,
        num_items=num_items,
        rest_lat=rest["lat"],
        rest_lng=rest["lng"],
        cust_lat=req.customer_lat,
        cust_lng=req.customer_lng,
        hour=datetime.now().hour,
    )
