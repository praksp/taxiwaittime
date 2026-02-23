import type { MenuItem } from '../types'

interface Props {
  items: MenuItem[]
  selected: Record<string, number>
  onAdd: (itemId: string) => void
  onRemove: (itemId: string) => void
  loading?: boolean
}

export function MenuSelector({ items, selected, onAdd, onRemove, loading }: Props) {
  return (
    <div className="menu-selector">
      <h3>Add Items</h3>
      {loading ? (
        <p className="loading">Loading menu...</p>
      ) : (
        <div className="menu-list">
          {items.map((item) => {
            const qty = selected[item.id] || 0
            return (
              <div key={item.id} className="menu-item">
                <div className="info">
                  <span className="name">{item.name}</span>
                  <span className="prep">~{item.prep_mins} min</span>
                </div>
                <div className="controls">
                  <button onClick={() => onRemove(item.id)} disabled={qty === 0} aria-label="Remove">
                    −
                  </button>
                  <span className="qty">{qty}</span>
                  <button onClick={() => onAdd(item.id)} aria-label="Add">
                    +
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
