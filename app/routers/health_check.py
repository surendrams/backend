from fastapi import APIRouter

router = APIRouter()


@router.get(path="/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "service": "stock-dashboard-api"
    }
