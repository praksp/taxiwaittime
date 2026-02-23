# Food Delivery ETA Service

A food delivery app that estimates arrival time based on order details, restaurant location, and delivery distance.

## Architecture

- **Backend**: Python + FastAPI (high throughput, async support)
- **Frontend**: React + TypeScript + Vite
- **Storage**: SQLite (no external DB needed for local dev)
- **Cache**: In-memory cache for hot data

## Quick Start

### Option A: Docker (recommended)

```bash
# From project root
docker compose up --build

# Frontend: http://localhost:5173
# Backend:  http://localhost:8080
```

Optional: For Google Places zip search, create `.env` with:
```
GOOGLE_API_KEY=your_api_key
```

### Option B: Local (no Docker)

```bash
export GOOGLE_API_KEY=your_api_key  # optional, for zip search
```

### 1. Backend (Python)

```bash
cd backend
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080
```

Backend runs at: http://localhost:8080

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:5173 (proxies API to backend)

### 3. Use the App

1. Choose a restaurant
2. Add menu items with quantity
3. Enter delivery coordinates (default: SF area)
4. Click **Get ETA** or **Place Order**

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/restaurants` | List restaurants |
| `GET` | `/api/v1/restaurants/{id}/menu` | Get menu items |
| `GET` | `/api/v1/restaurants/{id}/efficiency` | Get restaurant efficiency (success rate, on-time rate) |
| `GET` | `/api/v1/restaurants/search/by-zip?zip_code=94102` | Top 5 restaurants nearest to zip (Google Places) |
| `POST` | `/api/v1/eta/estimate` | Get ETA with confidence scores |
| `POST` | `/api/v1/eta/order` | Place order and get ETA |
| `GET` | `/api/v1/eta/track/{order_id}` | Track order status |

### Example: Estimate ETA

```bash
curl -X POST http://localhost:8080/api/v1/eta/estimate \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": "rest-1",
    "items": [{"menu_item_id": "item-1", "quantity": 2}],
    "customer_lat": 37.7749,
    "customer_lng": -122.4194
  }'
```

## ETA Calculation

The estimate combines:

1. **Prep time** — Base restaurant prep × item complexity × queue load
2. **Pickup time** — Driver to restaurant (nearest driver)
3. **Delivery time** — Restaurant to customer (Haversine distance)
4. **Buffer** — Dynamic buffer (higher during peak hours)

## ML Confidence Model

A RandomForest classifier predicts:

- **confidence_success** — P(successful delivery), based on restaurant, order size, distance, time
- **confidence_on_time** — P(delivered within promised ETA)

Trained on ~125 sample historical orders with varied outcomes. Falls back to restaurant efficiency rates when the model has insufficient data.

## Docker

- **backend**: Python 3.11, FastAPI, uvicorn. Port 8080.
- **frontend**: Node 20, Vite dev server. Port 5173. Proxies `/api` to backend.
- **Volume**: `backend_data` persists SQLite DB and ML model.

Containers communicate via Docker network; frontend proxies API requests to `http://backend:8080`.

## Project Structure

```
Uber/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app
│   │   ├── models.py        # Pydantic models
│   │   ├── database.py      # SQLite + queries
│   │   ├── cache.py         # In-memory cache
│   │   ├── geo.py           # Haversine distance
│   │   ├── seed.py          # Demo data
│   │   ├── routes/          # API routes
│   │   └── services/        # Business logic
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── types/
│   └── package.json
└── README.md
```
