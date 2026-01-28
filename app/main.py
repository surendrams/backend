from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers.health_check import router as healthCheckRouter
from app.routers.daily_stocks import router as dailyStocksRouter

app = FastAPI(
    title="Stock Dashboard API",
    description="Backend API for Stock Analysis Dashboard",
    version="0.1.0"
)

# CORS configuration to allow frontend access
app.add_middleware(
    middleware_class=CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Stock Dashboard API",
        "status": "running",
        "version": "0.1.0"
    }

app.include_router(
    router=healthCheckRouter,
    prefix="/api/v1",
    tags=["Health Check"]
)

app.include_router(
    router=dailyStocksRouter,
    prefix="/api/v1",
    tags=["Daily Stocks"]
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# Import routers here when created
# from app.routers import stocks
# app.include_router(stocks.router, prefix="/api", tags=["stocks"])
