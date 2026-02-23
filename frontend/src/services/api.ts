import axios from 'axios'
import type { Restaurant, MenuItem, OrderRequest, ETAResponse, OrderResponse } from '../types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

export async function fetchRestaurants(): Promise<Restaurant[]> {
  const { data } = await api.get<Restaurant[]>('/restaurants')
  return data
}

export async function fetchMenu(restaurantId: string): Promise<MenuItem[]> {
  const { data } = await api.get<MenuItem[]>(`/restaurants/${restaurantId}/menu`)
  return data
}

export async function estimateETA(request: OrderRequest): Promise<ETAResponse> {
  const { data } = await api.post<ETAResponse>('/eta/estimate', request)
  return data
}

export async function createOrder(request: OrderRequest): Promise<OrderResponse> {
  const { data } = await api.post<OrderResponse>('/eta/order', request)
  return data
}

export interface RestaurantEfficiency {
  restaurant_id: string
  total_orders: number
  success_rate: number
  on_time_rate: number
  avg_actual_delivery_minutes: number | null
}

export async function fetchRestaurantEfficiency(restaurantId: string): Promise<RestaurantEfficiency> {
  const { data } = await api.get<RestaurantEfficiency>(`/restaurants/${restaurantId}/efficiency`)
  return data
}

export interface GoogleRestaurant {
  name: string
  address: string
  lat: number
  lng: number
  place_id: string
  distance_km: number
  rating?: number
}

export interface ZipSearchResponse {
  zip_code: string
  zip_center: { lat: number; lng: number } | null
  restaurants: GoogleRestaurant[]
}

export async function searchRestaurantsByZip(zipCode: string): Promise<ZipSearchResponse> {
  const { data } = await api.get<ZipSearchResponse>('/restaurants/search/by-zip', {
    params: { zip_code: zipCode.trim() },
  })
  return data
}
