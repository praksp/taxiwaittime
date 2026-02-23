interface Props {
  lat: string
  lng: string
  onLatChange: (v: string) => void
  onLngChange: (v: string) => void
}

export function LocationInput({ lat, lng, onLatChange, onLngChange }: Props) {
  return (
    <div className="location-input">
      <h3>Delivery Location</h3>
      <p className="hint">Enter your coordinates (SF area: lat 37.77, lng -122.42)</p>
      <div className="coords">
        <div className="field">
          <label>Latitude</label>
          <input
            type="number"
            step="0.0001"
            value={lat}
            onChange={(e) => onLatChange(e.target.value)}
            placeholder="37.7749"
          />
        </div>
        <div className="field">
          <label>Longitude</label>
          <input
            type="number"
            step="0.0001"
            value={lng}
            onChange={(e) => onLngChange(e.target.value)}
            placeholder="-122.4194"
          />
        </div>
      </div>
    </div>
  )
}
