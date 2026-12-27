from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqladmin import Admin

from deckbyte_learn_api.admin.auth import admin_auth
from deckbyte_learn_api.admin.views import (
    CourseAdmin,
    EnrollmentAdmin,
    LessonAdmin,
    UserAdmin,
)
from deckbyte_learn_api.auth.router import router as auth_router
from deckbyte_learn_api.config import settings
from deckbyte_learn_api.courses.routers import router as courses_router
from deckbyte_learn_api.database import engine
from deckbyte_learn_api.health import router as health_router

app = FastAPI(title="Deckbyte Learn API", debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH"],
    allow_headers=["Content-Type"],
)

api_router = APIRouter(prefix="/api")
api_router.include_router(courses_router)
api_router.include_router(auth_router)

app.include_router(api_router)
app.include_router(health_router)

admin = Admin(app, engine, authentication_backend=admin_auth, base_url="/admin")
for view in (CourseAdmin, LessonAdmin, UserAdmin, EnrollmentAdmin):
    admin.add_view(view)
