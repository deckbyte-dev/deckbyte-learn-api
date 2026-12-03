from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from deckbyte_learn_api.enrollments.models import Enrollment


async def has_access(
    session: AsyncSession,
    user_id: int,
    course_id: int,
) -> bool:
    enrollment_id = await session.scalar(
        select(Enrollment.id).where(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course_id,
            Enrollment.is_active,
        )
    )

    return enrollment_id is not None
