from fastapi import APIRouter
from app.api.v1.endpoints import auth, health, clients, deals, organizations, tasks, note, invites, roles

api_v1_router = APIRouter()

api_v1_router.include_router(auth.router)
api_v1_router.include_router(health.router)
api_v1_router.include_router(clients.router)
api_v1_router.include_router(deals.router)
api_v1_router.include_router(organizations.router)
api_v1_router.include_router(tasks.router)
api_v1_router.include_router(note.router)
api_v1_router.include_router(invites.router)
api_v1_router.include_router(roles.router)