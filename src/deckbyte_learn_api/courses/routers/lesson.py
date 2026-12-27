from fastapi import APIRouter, status
from sqlalchemy import select

from deckbyte_learn_api.auth.dependencies import CurrentUser, OptionalUser
from deckbyte_learn_api.courses.bunny import build_embed_url
from deckbyte_learn_api.courses.models import LessonProgress
from deckbyte_learn_api.courses.schemas import PlayOut, ProgressIn
from deckbyte_learn_api.courses.service import get_accessible_lesson
from deckbyte_learn_api.database import SessionDep

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get("/{lesson_id}/play", response_model=PlayOut)
async def play_lesson(lesson_id: int, session: SessionDep, user: OptionalUser):
    lesson = await get_accessible_lesson(lesson_id, session, user)

    return PlayOut(embed_url=build_embed_url(lesson.bunny_video_id))


@router.put("/{lesson_id}/progress", status_code=status.HTTP_204_NO_CONTENT)
async def set_lesson_progress(
    lesson_id: int, session: SessionDep, user: CurrentUser, payload: ProgressIn
):
    lesson = await get_accessible_lesson(lesson_id, session, user)

    lesson_progress = await session.scalar(
        select(LessonProgress).where(
            LessonProgress.lesson_id == lesson.id, LessonProgress.user_id == user.id
        )
    )

    if lesson_progress is None:
        session.add(
            LessonProgress(
                user_id=user.id, lesson_id=lesson.id, is_completed=payload.completed
            )
        )

    else:
        lesson_progress.is_completed = payload.completed

    await session.commit()
