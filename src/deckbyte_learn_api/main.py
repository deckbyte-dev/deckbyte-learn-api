from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from deckbyte_learn_api.auth.router import router as auth_router
from deckbyte_learn_api.config import settings
from deckbyte_learn_api.courses.routers import router as courses_router
from deckbyte_learn_api.health import router as health_router

app = FastAPI(title="Deckbyte Learn API", debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

api_router = APIRouter(prefix="/api")
api_router.include_router(courses_router)
api_router.include_router(auth_router)

app.include_router(api_router)
app.include_router(health_router)
