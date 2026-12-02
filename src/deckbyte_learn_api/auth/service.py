from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from deckbyte_learn_api.auth.schemas import GoogleUser
from deckbyte_learn_api.users.models import User


async def get_or_create_user(session: AsyncSession, g: GoogleUser) -> User:
    user = await session.scalar(select(User).where(User.google_sub == g.sub))

    if user is None:
        user = User(
            email=g.email,
            google_sub=g.sub,
            name=g.name,
            picture=g.picture,
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)

    return user
