from typing import Annotated

from fastapi import Cookie, Depends, HTTPException

from deckbyte_learn_api.auth.security import decode_access_token
from deckbyte_learn_api.database import SessionDep
from deckbyte_learn_api.users.models import User


async def get_optional_user(
    session: SessionDep, access_token: Annotated[str | None, Cookie()] = None
) -> User | None:

    if access_token is None:
        return None

    user_id = decode_access_token(access_token)

    if user_id is None:
        return None

    user = await session.get(User, user_id)

    if user is None or not user.is_active:
        return None

    return user


OptionalUser = Annotated[User | None, Depends(get_optional_user)]


async def get_current_user(user: OptionalUser) -> User:

    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
