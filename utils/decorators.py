import functools
import logging
import time

from django.http import JsonResponse

from .exceptions import CustomHttpError

logger = logging.getLogger(__name__)


def handle_exception(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except CustomHttpError as ce:
            logger.error('CustomHttpError', ce)
            return JsonResponse(
                {
                    "message": ce.message,
                },
                status=ce.status_code)
        except Exception as e:
            logger.error('Exception', e)
            return JsonResponse(
                {
                    "message": f"Internal Server Error. {e}",
                },
                status=500)
    return wrapper


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f'Starting execution of method {func}')
        start_time = time.time()
        result = func(*args, **kwargs)
        time.sleep(3)
        print(
            f'Finished execution of method {func} in {(time.time()-start_time) * 1000}ms')
        return result

    return wrapper
