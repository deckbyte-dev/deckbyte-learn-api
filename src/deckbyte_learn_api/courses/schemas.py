from pydantic import BaseModel, ConfigDict


class CourseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str
    title: str
    description: str | None
    price: int


class LessonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    position: int
    is_free_preview: bool


class CourseDetailOut(CourseOut):
    lessons: list[LessonOut]
    has_access: bool


class PlayOut(BaseModel):
    embed_url: str
