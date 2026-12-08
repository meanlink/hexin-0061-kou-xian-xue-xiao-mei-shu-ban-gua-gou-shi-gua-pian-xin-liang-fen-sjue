from fastapi import APIRouter
from domain import display_routes, hang_routes

router = APIRouter()
router.include_router(hang_routes.router)
router.include_router(display_routes.router)
