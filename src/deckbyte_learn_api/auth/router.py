import asyncio

from fastapi import APIRouter, HTTPException, Response

from deckbyte_learn_api.auth.dependencies import CurrentUser
from deckbyte_learn_api.auth.google import verify_google_token
from deckbyte_learn_api.auth.schemas import GoogleLogin
from deckbyte_learn_api.auth.security import create_access_token
from deckbyte_learn_api.auth.service import get_or_create_user
from deckbyte_learn_api.config import settings
from deckbyte_learn_api.database import SessionDep
from deckbyte_learn_api.users.schemas import PhoneIn, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/google", response_model=UserOut)
async def google_login(body: GoogleLogin, response: Response, session: SessionDep):
    try:
        google_user = await asyncio.to_thread(verify_google_token, body.id_token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid Google token") from None

    if not google_user.email_verified:
        raise HTTPException(status_code=401, detail="Email not verified")

    user = await get_or_create_user(session, google_user)

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    response.set_cookie(
        key="access_token",
        value=create_access_token(user.id),
        httponly=True,
        secure=not settings.debug,
        samesite="lax",
        max_age=settings.jwt_expire_minutes * 60,
    )

    return user


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser):
    return user


@router.post("/logout", status_code=204)
async def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=not settings.debug,
        samesite="lax",
    )


@router.patch("/me", response_model=UserOut)
async def update_me(body: PhoneIn, user: CurrentUser, session: SessionDep):
    user.phone = body.phone
    await session.commit()
    await session.refresh(user)

    return user
