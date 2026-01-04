from django.utils import timezone

from utils.exceptions import BadRequestError, ConflictError, NotFoundError
from utils.utils import string_to_date


def validate_and_return_date(date_str: str | None):
    if date_str is None or len(date_str.strip()) == 0:
        date_str = timezone.now()
    else:
        date_str = string_to_date(date_str)
    return date_str


def _get_obj_by_id(model, _id: str | int, check_exists: bool = True):
    obj_filtered = model.objects.filter(id=_id)

    if check_exists is True and not obj_filtered.exists():
        raise NotFoundError(
            f"DB Object not found for model {model} and id {_id}")

    return obj_filtered.first()


def _bulk_update(model, objs: list):
    return model.objects.bulk_update(objs)


def _bulk_create(model, objs: list):
    return model.objects.bulk_create(objs)
