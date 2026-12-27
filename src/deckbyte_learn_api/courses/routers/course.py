from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from deckbyte_learn_api.auth.dependencies import OptionalUser
from deckbyte_learn_api.courses.models import Course, Lesson, LessonProgress
from deckbyte_learn_api.courses.schemas import CourseDetailOut, CourseOut, LessonOut
from deckbyte_learn_api.database import SessionDep
from deckbyte_learn_api.enrollments.service import has_access

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("", response_model=list[CourseOut])
async def list_courses(session: SessionDep):
    result = await session.scalars(
        select(Course).where(Course.is_published).order_by(Course.id)
    )

    return result.all()


@router.get("/{slug}", response_model=CourseDetailOut)
async def get_course(slug: str, session: SessionDep, user: OptionalUser):
    course = await session.scalar(
        select(Course).where(Course.slug == slug, Course.is_published)
    )

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    result = await session.scalars(
        select(Lesson).where(Lesson.course_id == course.id).order_by(Lesson.position)
    )

    lessons = result.all()

    completed_ids: set[int] = set()
    if user is not None:
        completed_result = await session.scalars(
            select(LessonProgress.lesson_id).where(
                LessonProgress.user_id == user.id,
                LessonProgress.is_completed,
                LessonProgress.lesson_id.in_([lesson.id for lesson in lessons]),
            )
        )
        completed_ids = set(completed_result.all())

    lesson_outs = []
    for lesson in lessons:
        lesson_out = LessonOut(
            id=lesson.id,
            title=lesson.title,
            position=lesson.position,
            is_free_preview=lesson.is_free_preview,
            completed=lesson.id in completed_ids,
        )

        lesson_outs.append(lesson_out)

    return CourseDetailOut(
        **CourseOut.model_validate(course).model_dump(),
        lessons=lesson_outs,
        has_access=user is not None and await has_access(session, user.id, course.id),
    )
