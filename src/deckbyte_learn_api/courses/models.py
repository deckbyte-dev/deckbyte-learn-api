from sqlalchemy import ForeignKey, String, Text, UniqueConstraint, event, select
from sqlalchemy.orm import Mapped, mapped_column, relationship

from deckbyte_learn_api.courses.utils import slugify
from deckbyte_learn_api.database import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    thumbnail_key: Mapped[str | None] = mapped_column(String(500))

    price: Mapped[int] = mapped_column(default=0)
    is_published: Mapped[bool] = mapped_column(default=False, server_default="false")

    thumbnail_file = None  # Only for upload field admin form

    def __str__(self) -> str:
        return self.title


class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (
        UniqueConstraint("course_id", "position", name="uq_lessons_course_position"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255))
    position: Mapped[int]
    bunny_video_id: Mapped[str] = mapped_column(String(100))
    is_free_preview: Mapped[bool] = mapped_column(default=False, server_default="false")

    course: Mapped[Course] = relationship()


class LessonProgress(Base):
    __tablename__ = "lesson_progress"

    __table_args__ = (
        UniqueConstraint("user_id", "lesson_id", name="uq_lesson_progress_user_lesson"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"))
    is_completed: Mapped[bool] = mapped_column(default=False, server_default="false")


@event.listens_for(Course, "before_insert")
def set_course_slug(mapper, connection, target: Course) -> None:
    if target.slug:
        return
    base = slugify(target.title)
    if not base:
        raise ValueError("Slug required: title has no English letters/digits")
    slug, n = base, 2
    while connection.scalar(select(Course.id).where(Course.slug == slug)):
        slug = f"{base}-{n}"
        n += 1
    target.slug = slug
