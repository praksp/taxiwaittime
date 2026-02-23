from typing import Optional, Dict, Any


class InMemoryCache:
    def __init__(self):
        self._restaurants: Dict[str, Any] = {}
        self._menu_items: Dict[str, Any] = {}

    def get_restaurant(self, id: str) -> Optional[Any]:
        return self._restaurants.get(id)

    def set_restaurant(self, restaurant: Any) -> None:
        self._restaurants[restaurant["id"]] = restaurant

    def get_menu_item(self, id: str) -> Optional[Any]:
        return self._menu_items.get(id)

    def set_menu_item(self, item: Any) -> None:
        self._menu_items[item["id"]] = item
