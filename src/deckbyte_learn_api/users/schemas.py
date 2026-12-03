from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    email: str
    name: str | None
    picture: str | None
    is_admin: bool
