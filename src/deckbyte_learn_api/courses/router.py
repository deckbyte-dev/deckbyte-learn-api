from fastapi import APIRouter
from sqlalchemy import select

from deckbyte_learn_api.courses.models import Course
from deckbyte_learn_api.courses.schemas import CourseOut
from deckbyte_learn_api.database import SessionDep

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=list[CourseOut])
async def list_courses(session: SessionDep):
    result = await session.scalars(
        select(Course).where(Course.is_published).order_by(Course.id)
    )

    return result.all()
