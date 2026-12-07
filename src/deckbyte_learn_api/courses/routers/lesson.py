from fastapi import APIRouter

from deckbyte_learn_api.auth.dependencies import CurrentUser
from deckbyte_learn_api.courses.bunny import build_embed_url
from deckbyte_learn_api.courses.schemas import PlayOut
from deckbyte_learn_api.courses.service import get_accessible_lesson
from deckbyte_learn_api.database import SessionDep

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get("/{lesson_id}/play", response_model=PlayOut)
async def play_lesson(lesson_id: int, session: SessionDep, user: CurrentUser):
    lesson = await get_accessible_lesson(lesson_id, session, user)

    return PlayOut(embed_url=build_embed_url(lesson.bunny_video_id))
