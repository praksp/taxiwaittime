export interface Restaurant {
  id: string
  name: string
  lat: number
  lng: number
  avg_prep_mins: number
  active_orders: number
}

export interface MenuItem {
  id: string
  name: string
  restaurant_id: string
  prep_mins: number
  complexity: number
}

export interface OrderItem {
  menu_item_id: string
  quantity: number
}

export interface OrderRequest {
  restaurant_id: string
  items: OrderItem[]
  customer_lat: number
  customer_lng: number
}

export interface ETABreakdown {
  prep_minutes: number
  pickup_minutes: number
  delivery_minutes: number
  buffer_minutes: number
}

export interface RestaurantConfidence {
  confidence_success: number
  confidence_on_time: number
}

export interface ETAResponse {
  estimated_minutes: number
  breakdown: ETABreakdown
  confidence?: RestaurantConfidence
}

export interface OrderResponse {
  order_id: string
  estimated_minutes: number
  breakdown: ETABreakdown
  confidence?: RestaurantConfidence
  status: string
}
