from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from deckbyte_learn_api.courses.models import Course, Lesson
from deckbyte_learn_api.enrollments.service import has_access
from deckbyte_learn_api.users.models import User


async def get_accessible_lesson(
    lesson_id: int, session: AsyncSession, user: User | None
) -> Lesson:
    lesson = await session.get(Lesson, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    course = await session.get(Course, lesson.course_id)
    if course is None or not course.is_published:
        raise HTTPException(status_code=404, detail="Lesson not found")

    if lesson.is_free_preview:
        return lesson

    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    if not await has_access(session, user.id, lesson.course_id):
        raise HTTPException(status_code=403, detail="Not enrolled")

    return lesson
