from pydantic import BaseModel


class GoogleLogin(BaseModel):
    id_token: str


class GoogleUser(BaseModel):
    sub: str
    email: str
    email_verified: bool
    name: str | None = None
    picture: str | None = None
