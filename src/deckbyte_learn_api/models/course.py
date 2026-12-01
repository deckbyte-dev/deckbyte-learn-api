from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from deckbyte_learn_api.database import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    price: Mapped[int] = mapped_column(default=0)
    is_published: Mapped[bool] = mapped_column(default=False, server_default="false")
