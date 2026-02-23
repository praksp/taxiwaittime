from pydantic import BaseModel
from datetime import datetime
from typing import List


class OrderItem(BaseModel):
    menu_item_id: str
    quantity: int


class OrderRequest(BaseModel):
    restaurant_id: str
    items: List[OrderItem]
    customer_lat: float
    customer_lng: float


class Restaurant(BaseModel):
    id: str
    name: str
    lat: float
    lng: float
    avg_prep_mins: float
    active_orders: int = 0


class MenuItem(BaseModel):
    id: str
    name: str
    restaurant_id: str
    prep_mins: float
    complexity: float


class ETABreakdown(BaseModel):
    prep_minutes: float
    pickup_minutes: float
    delivery_minutes: float
    buffer_minutes: float


class RestaurantConfidence(BaseModel):
    confidence_success: float
    confidence_on_time: float


class ETAResponse(BaseModel):
    estimated_minutes: int
    breakdown: ETABreakdown
    confidence: RestaurantConfidence | None = None


class Order(BaseModel):
    id: str
    restaurant_id: str
    items: List[OrderItem]
    customer_lat: float
    customer_lng: float
    status: str
    eta_minutes: int
    created_at: datetime
