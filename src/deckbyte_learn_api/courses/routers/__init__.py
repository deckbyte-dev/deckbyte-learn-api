from fastapi import APIRouter

from deckbyte_learn_api.courses.routers.course import router as course_router
from deckbyte_learn_api.courses.routers.lesson import router as lesson_router

router = APIRouter()
router.include_router(course_router)
router.include_router(lesson_router)
