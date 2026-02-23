from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes import eta, restaurants
from app.seed import seed_data
from app.seed_orders import seed_order_history
from app.services.confidence_model import train_model

app = FastAPI(
    title="Food Delivery ETA Service",
    description="Estimated Time of Arrival API for food delivery",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(eta.router, prefix="/api/v1")
app.include_router(restaurants.router, prefix="/api/v1")


@app.on_event("startup")
def startup():
    init_db()
    seed_data()
    seed_order_history()
    if train_model():
        print("ML confidence model trained")


@app.get("/health")
def health():
    return {"status": "ok"}
