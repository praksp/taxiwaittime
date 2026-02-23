"""
Google Places & Geocoding integration for restaurant search by zip code.
Requires GOOGLE_API_KEY environment variable.
"""
import os
from typing import List, Optional, Tuple

import httpx
from app.geo import haversine


def _get_api_key() -> Optional[str]:
    return os.environ.get("GOOGLE_API_KEY") or os.environ.get("GOOGLE_PLACES_API_KEY")


def geocode_zip(zip_code: str) -> Optional[Tuple[float, float]]:
    """Convert zip code to (lat, lng). Returns None if not found or API key missing."""
    api_key = _get_api_key()
    if not api_key:
        return None

    url = "https://maps.googleapis.com/maps/api/geocode/json"
    params = {"address": zip_code, "key": api_key}

    with httpx.Client(timeout=10.0) as client:
        resp = client.get(url, params=params)
        if resp.status_code != 200:
            return None

        data = resp.json()
        if data.get("status") != "OK" or not data.get("results"):
            return None

        loc = data["results"][0]["geometry"]["location"]
        return (loc["lat"], loc["lng"])


def search_restaurants_near(zip_code: str, limit: int = 5) -> dict:
    """
    Search for restaurants near a zip code. Returns top `limit` closest by distance.
    Returns: { zip_center: { lat, lng }, restaurants: [{ name, address, lat, lng, place_id, distance_km, rating? }] }
    """
    coords = geocode_zip(zip_code)
    if not coords:
        return {"zip_center": None, "restaurants": []}

    lat, lng = coords
    api_key = _get_api_key()
    if not api_key:
        return []

    url = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "radius": 5000,
        "type": "restaurant",
        "key": api_key,
    }

    with httpx.Client(timeout=10.0) as client:
        resp = client.get(url, params=params)
        if resp.status_code != 200:
            return []

        data = resp.json()
        if data.get("status") not in ("OK", "ZERO_RESULTS"):
            return {"zip_center": {"lat": lat, "lng": lng}, "restaurants": []}

        results = data.get("results", [])
        if not results:
            return {"zip_center": {"lat": lat, "lng": lng}, "restaurants": []}

        # Compute distance and sort
        with_distance = []
        for r in results:
            geom = r.get("geometry", {})
            loc = geom.get("location", {})
            r_lat = loc.get("lat", lat)
            r_lng = loc.get("lng", lng)
            dist = haversine(lat, lng, r_lat, r_lng)
            with_distance.append(
                {
                    "name": r.get("name", "Unknown"),
                    "address": r.get("vicinity", ""),
                    "lat": r_lat,
                    "lng": r_lng,
                    "place_id": r.get("place_id", ""),
                    "distance_km": round(dist, 2),
                    "rating": r.get("rating"),
                }
            )

        with_distance.sort(key=lambda x: x["distance_km"])
        return {
            "zip_center": {"lat": lat, "lng": lng},
            "restaurants": with_distance[:limit],
        }
