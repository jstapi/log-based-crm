from fastapi import APIRouter
from app.api.v1.endpoints import auth, health, clients, deals

api_v1_router = APIRouter()

api_v1_router.include_router(auth.router)
api_v1_router.include_router(health.router)
api_v1_router.include_router(clients.router)
api_v1_router.include_router(deals.router)