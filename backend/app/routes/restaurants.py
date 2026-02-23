from fastapi import APIRouter, HTTPException

from app import database, cache

router = APIRouter(prefix="/restaurants", tags=["restaurants"])
c = cache.InMemoryCache()


@router.get("")
def list_restaurants():
    return database.list_restaurants()


@router.get("/search/by-zip")
def search_restaurants_by_zip(zip_code: str):
    """Search top 5 restaurants nearest to zip code via Google Places."""
    from app.services.google_places import search_restaurants_near

    zip_code = zip_code.strip()
    if not zip_code:
        raise HTTPException(status_code=400, detail="zip_code is required")

    data = search_restaurants_near(zip_code, limit=5)
    if not data.get("restaurants"):
        raise HTTPException(
            status_code=404,
            detail="No restaurants found. Check zip code or set GOOGLE_API_KEY.",
        )
    return {"zip_code": zip_code, "zip_center": data["zip_center"], "restaurants": data["restaurants"]}


@router.get("/{restaurant_id}/menu")
def get_menu(restaurant_id: str):
    items = database.get_menu_items_by_restaurant(restaurant_id)
    for item in items:
        c.set_menu_item(item)
    return items


@router.get("/{restaurant_id}/efficiency")
def get_restaurant_efficiency(restaurant_id: str):
    eff = database.get_restaurant_efficiency(restaurant_id)
    if eff is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return eff
