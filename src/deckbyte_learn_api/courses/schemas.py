from pydantic import BaseModel, ConfigDict, computed_field

from deckbyte_learn_api.storage import media_url


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    description: str | None
    thumbnail_key: str | None = None
    price: int

    @computed_field
    @property
    def thumbnail_url(self) -> str | None:
        return media_url(self.thumbnail_key)


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    position: int
    completed: bool
    is_free_preview: bool


class CourseDetailOut(CourseOut):
    lessons: list[LessonOut]
    has_access: bool


class PlayOut(BaseModel):
    embed_url: str


class ProgressIn(BaseModel):
    completed: bool
