from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import init_db
from app.core.middleware import GlobalExceptionMiddleware
from app.api import auth, rides, websockets

import app.models  # Required for declarative Base to see tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initializes DB schema natively on startup (Fallback to Alembic later)
    await init_db()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for KeraRide Platform",
    version="1.0.0",
    lifespan=lifespan
)
app.add_middleware(GlobalExceptionMiddleware)

# CORS Policy (Crucial for Next.js Frontend Integration)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Authentication"])
app.include_router(rides.router, prefix=f"{settings.API_V1_STR}/rides", tags=["Rides Mapping Session"])
app.include_router(websockets.router, prefix=f"{settings.API_V1_STR}/ws", tags=["Real-Time Operations"])

@app.get("/health")
async def health_check():
    """ Health check for AWS/Docker Load Balancers """
    return {"status": "healthy", "version": "1.0.0"}
