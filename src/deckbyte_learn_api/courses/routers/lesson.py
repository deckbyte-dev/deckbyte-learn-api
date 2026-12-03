from fastapi import APIRouter, HTTPException

from deckbyte_learn_api.auth.dependencies import CurrentUser
from deckbyte_learn_api.courses.bunny import build_embed_url
from deckbyte_learn_api.courses.models import Course, Lesson
from deckbyte_learn_api.courses.schemas import PlayOut
from deckbyte_learn_api.database import SessionDep
from deckbyte_learn_api.enrollments.service import has_access

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get("/{lesson_id}/play", response_model=PlayOut)
async def play_lesson(lesson_id: int, session: SessionDep, user: CurrentUser):
    lesson = await session.get(Lesson, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    course = await session.get(Course, lesson.course_id)
    if course is None or not course.is_published:
        raise HTTPException(status_code=404, detail="Lesson not found")

    if not lesson.is_free_preview and not await has_access(
        session, user.id, lesson.course_id
    ):
        raise HTTPException(status_code=403, detail="Not enrolled")

    return PlayOut(embed_url=build_embed_url(lesson.bunny_video_id))
