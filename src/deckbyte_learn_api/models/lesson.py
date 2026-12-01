from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from deckbyte_learn_api.database import Base


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        UniqueConstraint("course_id", "position", name="uq_lessons_course_position"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses_id", ondelete="CASECADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    position: Mapped[int]
    bunny_video_id: Mapped[str] = mapped_column(String(100))
    is_free_preview: Mapped[bool] = mapped_column(default=False, server_default="false")
