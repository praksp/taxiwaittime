import type { ETABreakdown, RestaurantConfidence } from '../types'

interface Props {
  minutes: number
  breakdown: ETABreakdown
  confidence?: RestaurantConfidence | null
}

export function ETADisplay({ minutes, breakdown, confidence }: Props) {
  const total = breakdown.prep_minutes + breakdown.pickup_minutes + breakdown.delivery_minutes + breakdown.buffer_minutes
  const pct = (v: number) => (total > 0 ? (v / total) * 100 : 0)

  return (
    <div className="eta-display">
      <div className="eta-main">
        <span className="minutes">{minutes}</span>
        <span className="unit">min</span>
      </div>
      <p className="eta-label">Estimated delivery time</p>
      {confidence && (
        <div className="confidence">
          <span title="Likelihood of successful delivery">Success: {(confidence.confidence_success * 100).toFixed(0)}%</span>
          <span title="Likelihood of delivering on time">On-time: {(confidence.confidence_on_time * 100).toFixed(0)}%</span>
        </div>
      )}
      <div className="breakdown">
        <div className="bar" style={{ width: '100%' }}>
          <div
            className="segment prep"
            style={{ width: `${pct(breakdown.prep_minutes)}%` }}
            title={`Prep: ${breakdown.prep_minutes} min`}
          />
          <div
            className="segment pickup"
            style={{ width: `${pct(breakdown.pickup_minutes)}%` }}
            title={`Pickup: ${breakdown.pickup_minutes} min`}
          />
          <div
            className="segment delivery"
            style={{ width: `${pct(breakdown.delivery_minutes)}%` }}
            title={`Delivery: ${breakdown.delivery_minutes} min`}
          />
          <div
            className="segment buffer"
            style={{ width: `${pct(breakdown.buffer_minutes)}%` }}
            title={`Buffer: ${breakdown.buffer_minutes} min`}
          />
        </div>
        <div className="legend">
          <span className="prep">Prep {breakdown.prep_minutes}m</span>
          <span className="pickup">Pickup {breakdown.pickup_minutes}m</span>
          <span className="delivery">Delivery {breakdown.delivery_minutes}m</span>
          <span className="buffer">Buffer {breakdown.buffer_minutes}m</span>
        </div>
      </div>
    </div>
  )
}
