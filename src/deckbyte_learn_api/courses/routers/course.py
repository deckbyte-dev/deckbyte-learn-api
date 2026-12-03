from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from deckbyte_learn_api.courses.models import Course, Lesson
from deckbyte_learn_api.courses.schemas import CourseDetailOut, CourseOut, LessonOut
from deckbyte_learn_api.database import SessionDep

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=list[CourseOut])
async def list_courses(session: SessionDep):
    result = await session.scalars(
        select(Course).where(Course.is_published).order_by(Course.id)
    )

    return result.all()


@router.get("/{slug}", response_model=CourseDetailOut)
async def get_course(slug: str, session: SessionDep):
    course = await session.scalar(
        select(Course).where(Course.slug == slug, Course.is_published)
    )

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    result = await session.scalars(
        select(Lesson).where(Lesson.course_id == course.id).order_by(Lesson.position)
    )

    lessons = result.all()

    return CourseDetailOut(
        **CourseOut.model_validate(course).model_dump(),
        lessons=[LessonOut.model_validate(lesson) for lesson in lessons],
    )
