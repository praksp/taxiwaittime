import { useState, useEffect, useCallback } from 'react'
import { RestaurantSelector } from './components/RestaurantSelector'
import { MenuSelector } from './components/MenuSelector'
import { LocationInput } from './components/LocationInput'
import { ZipSearch } from './components/ZipSearch'
import { ETADisplay } from './components/ETADisplay'
import { fetchRestaurants, fetchMenu, estimateETA, createOrder } from './services/api'
import type { Restaurant, MenuItem, OrderItem } from './types'
import './App.css'

const DEFAULT_LAT = 37.7749
const DEFAULT_LNG = -122.4194

function App() {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [menuItems, setMenuItems] = useState<MenuItem[]>([])
  const [selectedRestaurant, setSelectedRestaurant] = useState<string | null>(null)
  const [selectedItems, setSelectedItems] = useState<Record<string, number>>({})
  const [lat, setLat] = useState(String(DEFAULT_LAT))
  const [lng, setLng] = useState(String(DEFAULT_LNG))
  const [eta, setEta] = useState<{ minutes: number; breakdown: { prep_minutes: number; pickup_minutes: number; delivery_minutes: number; buffer_minutes: number }; confidence?: { confidence_success: number; confidence_on_time: number } } | null>(null)
  const [orderId, setOrderId] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [menuLoading, setMenuLoading] = useState(false)
  const [etaLoading, setEtaLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchRestaurants()
      .then(setRestaurants)
      .catch((e) => setError(e.message || 'Failed to load restaurants'))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!selectedRestaurant) {
      setMenuItems([])
      return
    }
    setMenuLoading(true)
    setSelectedItems({})
    setEta(null)
    fetchMenu(selectedRestaurant)
      .then(setMenuItems)
      .catch((e) => setError(e.message || 'Failed to load menu'))
      .finally(() => setMenuLoading(false))
  }, [selectedRestaurant])

  const handleGetETA = useCallback(() => {
    const items: OrderItem[] = Object.entries(selectedItems)
      .filter(([, qty]) => qty > 0)
      .map(([menu_item_id, quantity]) => ({ menu_item_id, quantity }))

    if (!selectedRestaurant || items.length === 0) {
      setError('Select a restaurant and add items')
      return
    }

    const latNum = parseFloat(lat)
    const lngNum = parseFloat(lng)
    if (isNaN(latNum) || isNaN(lngNum)) {
      setError('Enter valid coordinates')
      return
    }

    setError(null)
    setEtaLoading(true)
    setEta(null)

    estimateETA({
      restaurant_id: selectedRestaurant,
      items,
      customer_lat: latNum,
      customer_lng: lngNum,
    })
      .then((res) =>
        setEta({
          minutes: res.estimated_minutes,
          breakdown: res.breakdown,
          confidence: res.confidence,
        })
      )
      .catch((e) => setError(e.response?.data?.detail || e.message || 'Failed to get ETA'))
      .finally(() => setEtaLoading(false))
  }, [selectedRestaurant, selectedItems, lat, lng])

  const handlePlaceOrder = useCallback(() => {
    const items: OrderItem[] = Object.entries(selectedItems)
      .filter(([, qty]) => qty > 0)
      .map(([menu_item_id, quantity]) => ({ menu_item_id, quantity }))

    if (!selectedRestaurant || items.length === 0) {
      setError('Select a restaurant and add items')
      return
    }

    const latNum = parseFloat(lat)
    const lngNum = parseFloat(lng)
    if (isNaN(latNum) || isNaN(lngNum)) {
      setError('Enter valid coordinates')
      return
    }

    setError(null)
    setEtaLoading(true)
    setOrderId(null)
    setEta(null)

    createOrder({
      restaurant_id: selectedRestaurant,
      items,
      customer_lat: latNum,
      customer_lng: lngNum,
    })
      .then((res) => {
        setOrderId(res.order_id)
        setEta({
          minutes: res.estimated_minutes,
          breakdown: res.breakdown,
          confidence: res.confidence,
        })
      })
      .catch((e) => setError(e.response?.data?.detail || e.message || 'Failed to place order'))
      .finally(() => setEtaLoading(false))
  }, [selectedRestaurant, selectedItems, lat, lng])

  const addItem = (id: string) => setSelectedItems((prev) => ({ ...prev, [id]: (prev[id] || 0) + 1 }))
  const removeItem = (id: string) =>
    setSelectedItems((prev) => {
      const next = { ...prev }
      if (next[id] <= 1) delete next[id]
      else next[id]--
      return next
    })

  const canSubmit = selectedRestaurant && Object.values(selectedItems).some((q) => q > 0)

  return (
    <div className="app">
      <header>
        <h1>Food Delivery ETA</h1>
        <p>Enter your order and get an estimated arrival time</p>
      </header>

      <main>
        <section className="order-section">
          <ZipSearch
            onZipCenter={(lat, lng) => {
              setLat(String(lat))
              setLng(String(lng))
            }}
          />
          <RestaurantSelector
            restaurants={restaurants}
            selected={selectedRestaurant}
            onSelect={setSelectedRestaurant}
            loading={loading}
          />

          {selectedRestaurant && (
            <MenuSelector
              items={menuItems}
              selected={selectedItems}
              onAdd={addItem}
              onRemove={removeItem}
              loading={menuLoading}
            />
          )}

          <LocationInput lat={lat} lng={lng} onLatChange={setLat} onLngChange={setLng} />

          {error && <div className="error">{error}</div>}

          <div className="actions">
            <button onClick={handleGetETA} disabled={!canSubmit || etaLoading}>
              {etaLoading ? 'Calculating...' : 'Get ETA'}
            </button>
            <button onClick={handlePlaceOrder} disabled={!canSubmit || etaLoading} className="primary">
              {etaLoading ? 'Placing...' : 'Place Order'}
            </button>
          </div>
        </section>

        <section className="result-section">
          {eta && <ETADisplay minutes={eta.minutes} breakdown={eta.breakdown} confidence={eta.confidence} />}
          {orderId && (
            <div className="order-confirmation">
              <p>Order placed! ID: <code>{orderId}</code></p>
              <p>Track at <code>GET /api/v1/eta/track/{orderId}</code></p>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
