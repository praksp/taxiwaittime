import { useEffect, useState } from 'react'
import type { Restaurant } from '../types'
import { fetchRestaurantEfficiency } from '../services/api'

interface Props {
  restaurants: Restaurant[]
  selected: string | null
  onSelect: (id: string) => void
  loading?: boolean
}

export function RestaurantSelector({ restaurants, selected, onSelect, loading }: Props) {
  const [efficiency, setEfficiency] = useState<{ success_rate: number; on_time_rate: number; total_orders: number } | null>(null)

  useEffect(() => {
    if (!selected) {
      setEfficiency(null)
      return
    }
    fetchRestaurantEfficiency(selected)
      .then((e) => setEfficiency({ success_rate: e.success_rate, on_time_rate: e.on_time_rate, total_orders: e.total_orders }))
      .catch(() => setEfficiency(null))
  }, [selected])

  return (
    <div className="restaurant-selector">
      <h3>Choose Restaurant</h3>
      {loading ? (
        <p className="loading">Loading restaurants...</p>
      ) : (
        <>
          <div className="restaurant-grid">
            {restaurants.map((r) => (
              <button
                key={r.id}
                className={`restaurant-card ${selected === r.id ? 'selected' : ''}`}
                onClick={() => onSelect(r.id)}
              >
                <span className="name">{r.name}</span>
                <span className="meta">~{r.avg_prep_mins} min prep</span>
              </button>
            ))}
          </div>
          {efficiency && efficiency.total_orders > 0 && (
            <div className="efficiency-badge">
              <span>Success: {(efficiency.success_rate * 100).toFixed(0)}%</span>
              <span>On-time: {(efficiency.on_time_rate * 100).toFixed(0)}%</span>
              <span>({efficiency.total_orders} orders)</span>
            </div>
          )}
        </>
      )}
    </div>
  )
}
