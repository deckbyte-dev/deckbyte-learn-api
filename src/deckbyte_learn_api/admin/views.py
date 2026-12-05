from sqladmin import ModelView
from sqladmin.filters import BooleanFilter, ForeignKeyFilter
from wtforms.validators import Optional

from deckbyte_learn_api.courses.models import Course, Lesson
from deckbyte_learn_api.enrollments.models import Enrollment
from deckbyte_learn_api.users.models import User


class CourseAdmin(ModelView, model=Course):
    name = "Course"
    name_plural = "Courses"
    icon = "fa-solid fa-book"

    column_list = [
        Course.id,
        Course.title,
        Course.slug,
        Course.price,
        Course.is_published,
    ]
    column_searchable_list = [Course.title, Course.slug]
    column_default_sort = [(Course.id, True)]
    form_args = {"slug": {"validators": [Optional()]}}
    form_widget_args = {"slug": {"required": False}}


class LessonAdmin(ModelView, model=Lesson):
    name = "Lesson"
    name_plural = "Lessons"
    icon = "fa-solid fa-video"

    column_list = [
        Lesson.id,
        Lesson.course,
        Lesson.position,
        Lesson.title,
        Lesson.is_free_preview,
    ]
    column_searchable_list = [Lesson.title]
    column_default_sort = [(Lesson.course_id, False), (Lesson.position, False)]
    column_filters = [
        ForeignKeyFilter(
            Lesson.course_id, Course.title, foreign_model=Course, title="Course"
        ),
        BooleanFilter(Lesson.is_free_preview),
    ]


class UserAdmin(ModelView, model=User):
    name = "User"
    name_plural = "Users"
    icon = "fa-solid fa-user"

    column_list = [User.id, User.email, User.name, User.is_active, User.is_admin]
    column_searchable_list = [User.email]
    column_default_sort = [(User.id, True)]
    form_excluded_columns = [User.google_sub]
    can_create = False


class EnrollmentAdmin(ModelView, model=Enrollment):
    name = "Enrollment"
    name_plural = "Enrollments"
    icon = "fa-solid fa-unlock"

    column_list = [
        Enrollment.id,
        Enrollment.user,
        Enrollment.course,
        Enrollment.is_active,
        Enrollment.created_at,
    ]
    column_searchable_list = [Enrollment.payment_ref]
    column_default_sort = [(Enrollment.id, True)]

    column_filters = [
        ForeignKeyFilter(
            Enrollment.course_id, Course.title, foreign_model=Course, title="Course"
        ),
        BooleanFilter(Enrollment.is_active),
    ]
