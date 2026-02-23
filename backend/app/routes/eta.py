from fastapi import APIRouter, HTTPException

from app.models import OrderRequest, ETAResponse
from app import database, cache
from app.services.eta_service import estimate_eta

router = APIRouter(prefix="/eta", tags=["eta"])
c = cache.InMemoryCache()


@router.post("/estimate", response_model=ETAResponse)
def estimate(request: OrderRequest):
    if not request.restaurant_id or not request.items:
        raise HTTPException(status_code=400, detail="restaurant_id and items are required")

    try:
        return estimate_eta(request, c)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/order")
def estimate_and_create_order(request: OrderRequest):
    if not request.restaurant_id or not request.items:
        raise HTTPException(status_code=400, detail="restaurant_id and items are required")

    try:
        resp = estimate_eta(request, c)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    items_data = [{"menu_item_id": i.menu_item_id, "quantity": i.quantity} for i in request.items]
    order = database.create_order(
        request.restaurant_id,
        request.customer_lat,
        request.customer_lng,
        items_data,
        resp.estimated_minutes,
    )

    return {
        "order_id": order["id"],
        "estimated_minutes": resp.estimated_minutes,
        "breakdown": resp.breakdown.model_dump(),
        "confidence": resp.confidence.model_dump() if resp.confidence else None,
        "status": order["status"],
    }


@router.get("/track/{order_id}")
def track_order(order_id: str):
    order = database.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")

    return {
        "order_id": order["id"],
        "eta_minutes": order["eta_minutes"],
        "status": order["status"],
        "created_at": order["created_at"],
    }
