import secrets

from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request

from deckbyte_learn_api.config import settings


def _same(a: str, b: str) -> bool:
    return secrets.compare_digest(a.encode(), b.encode())


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        username = str(form.get("username", ""))
        password = str(form.get("password", ""))

        user_ok = _same(username, settings.admin_username)
        pass_ok = _same(password, settings.admin_password)

        if not (user_ok and pass_ok):
            return False

        request.session.update({"admin": True})
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return bool(request.session.get("admin"))


admin_auth = AdminAuth(
    secret_key=settings.admin_session_secret,
    https_only=not settings.debug,
    same_site="strict",
    max_age=60 * 60 * 8,
)
