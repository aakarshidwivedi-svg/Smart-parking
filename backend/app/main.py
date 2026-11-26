import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .seed import seed_database
from .websocket_manager import ws_manager

# Import all routers
from .routers import (
    auth_routes,
    facility_routes,
    booking_routes,
    session_routes,
    payment_routes,
    admin_routes,
    sensor_routes,
    notification_routes,
    os_lab_routes
)

# Initialize database schema and seeds
Base.metadata.create_all(bind=engine)
try:
    seed_database()
except Exception as e:
    print(f"Seed note: {e}")

app = FastAPI(
    title="ParkFlow API",
    description="Enterprise Smart Parking Management Platform Backend & OS Concurrency Engine",
    version="2.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(auth_routes.router)
app.include_router(facility_routes.router)
app.include_router(booking_routes.router)
app.include_router(session_routes.router)
app.include_router(payment_routes.router)
app.include_router(admin_routes.router)
app.include_router(sensor_routes.router)
app.include_router(notification_routes.router)
app.include_router(os_lab_routes.router)

@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep-alive heartbeat receiver
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)

@app.get("/")
def root_status():
    return {
        "service": "ParkFlow Enterprise API",
        "tagline": "Smart parking. Seamless journeys.",
        "status": "online",
        "docs": "/docs",
        "health": "/api/health"
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ParkFlow Enterprise API",
        "version": "2.0.0",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "os_engine": "Active (Mutex Locks, Semaphores, Banker's Algorithm, Priority Queue)"
    }
