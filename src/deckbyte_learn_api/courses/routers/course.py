from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from deckbyte_learn_api.auth.dependencies import CurrentUser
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
async def get_course(slug: str, session: SessionDep, user: CurrentUser):
    course = await session.scalar(
        select(Course).where(Course.slug == slug, Course.is_published)
    )

    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")

    result = await session.scalars(
        select(Lesson).where(Lesson.course_id == course.id).order_by(Lesson.position)
    )

    lessons = result.all()

    lessons_dict = []
    for lesson in lessons:
        progress = await session.scalar(
            select(LessonProgress).where(
                LessonProgress.lesson_id == lesson.id, LessonProgress.user_id == user.id
            )
        )

        lesson_dict = LessonOut(
            id=lesson.id,
            title=lesson.title,
            position=lesson.position,
            is_free_preview=lesson.is_free_preview,
            completed=progress.is_completed if progress else False,
        ).model_dump()

        lessons_dict.append(lesson_dict)

    return CourseDetailOut(
        **CourseOut.model_validate(course).model_dump(),
        lessons=lessons_dict,
        has_access=await has_access(session, user.id, course.id),
    )
