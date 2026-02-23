import { useState } from 'react'
import { searchRestaurantsByZip } from '../services/api'
import type { GoogleRestaurant } from '../services/api'

interface Props {
  onZipCenter?: (lat: number, lng: number) => void
}

export function ZipSearch({ onZipCenter }: Props) {
  const [zipCode, setZipCode] = useState('')
  const [restaurants, setRestaurants] = useState<GoogleRestaurant[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSearch = async () => {
    const zip = zipCode.trim()
    if (!zip) return

    setError(null)
    setLoading(true)
    setRestaurants([])

    try {
      const res = await searchRestaurantsByZip(zip)
      setRestaurants(res.restaurants)
      if (res.zip_center && onZipCenter) {
        onZipCenter(res.zip_center.lat, res.zip_center.lng)
      }
    } catch (e: unknown) {
      const err = e as { response?: { data?: { detail?: string } }; message?: string }
      setError(err.response?.data?.detail || err.message || 'Search failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="zip-search">
      <h3>Search Restaurants by Zip Code</h3>
      <div className="zip-input-row">
        <input
          type="text"
          placeholder="e.g. 94102"
          value={zipCode}
          onChange={(e) => setZipCode(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
        />
        <button onClick={handleSearch} disabled={loading || !zipCode.trim()}>
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>
      {error && <div className="error-inline">{error}</div>}
      {restaurants.length > 0 && (
        <div className="google-restaurants">
          <p className="result-label">Top 5 restaurants closest to {zipCode}:</p>
          <ol className="restaurant-list">
            {restaurants.map((r, i) => (
              <li key={r.place_id || i} className="google-restaurant-card">
                <span className="rank">{i + 1}</span>
                <div className="info">
                  <span className="name">{r.name}</span>
                  <span className="address">{r.address}</span>
                  <span className="meta">
                    {r.distance_km.toFixed(1)} km away
                    {r.rating != null && ` • ${r.rating}★`}
                  </span>
                </div>
              </li>
            ))}
          </ol>
        </div>
      )}
    </div>
  )
}
