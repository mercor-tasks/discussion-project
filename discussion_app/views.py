import json

from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt

from utils.decorators import handle_exception
from utils.exceptions import (BadRequestError, ForbiddenError,
                              MethodNotAllowedError, NotFoundError)
from utils.utils import _gen_uuid
from utils.validators import validate_none_empty

from .db_query import _get_obj_by_id
from .models import Comment, CommentVote, Post, PostVote, SiteUser

RESPONSE_OK = {
    'message': 'ok',
}


def wrap_get_db_obj_bad_request(model, _id: str | int):
    try:
        return _get_obj_by_id(model, _id)
    except NotFoundError as e:
        raise BadRequestError(e.message)


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class CrudView(View):

    def __init__(self, model, enabled_methods=['GET', 'POST', 'PUT', 'DELETE'], **kwargs):
        super().__init__(**kwargs)
        self.model = model
        self.get_enabled = 'GET' in enabled_methods
        self.post_enabled = 'POST' in enabled_methods
        self.put_enabled = 'PUT' in enabled_methods
        self.delete_enabled = 'DELETE' in enabled_methods

    def get(self, request):
        if not self.get_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

        _id = request.GET.get('id')
        obj = _get_obj_by_id(self.model, _id)
        return JsonResponse(obj._to_json())

    def post(self, request):
        if not self.post_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

        body = json.loads(request.body)
        model_obj = self.model(**body)
        model_obj.save()
        return JsonResponse(model_obj._to_json())

    def put(self, request):
        if not self.put_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')

    def delete(self, request):
        if not self.delete_enabled:
            raise MethodNotAllowedError(f'{request.method} not allowed')


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class UsersView(CrudView):

    def __init__(self, **kwargs):
        super().__init__(SiteUser, ['GET'])


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class PostsView(CrudView):

    def __init__(self, **kwargs):
        super().__init__(Post, ['GET', 'POST'])

    def post(self, request):
        data = json.loads(request.body)

        content = data.get('content')
        posted_by_user_id = data.get('sessionUserId')

        validate_none_empty(content, 'Post Content')
        validate_none_empty(posted_by_user_id, 'User Id')

        posted_by = wrap_get_db_obj_bad_request(SiteUser,
                                                posted_by_user_id)
        _post = Post.objects.create(
            content=content,
            posted_by=posted_by,
        )

        return JsonResponse(_post._to_json())


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class CommentsView(CrudView):

    def __init__(self, **kwargs):
        super().__init__(Comment, ['GET', 'POST'])

    def post(self, request):
        data = json.loads(request.body)

        content = data.get('content')
        post_id = data.get('postId')
        commented_by_user_id = data.get('sessionUserId')
        parent_comment_id = data.get('parentCommentId')

        validate_none_empty(content, 'Comment Content')
        validate_none_empty(post_id, 'Post Id')
        validate_none_empty(commented_by_user_id, 'User Id')

        parent_comment = None
        if parent_comment_id is not None and \
                len(parent_comment_id.strip()) > 0:
            parent_comment = wrap_get_db_obj_bad_request(Comment,
                                                         parent_comment_id)

        post = wrap_get_db_obj_bad_request(Post, post_id)
        commented_by = wrap_get_db_obj_bad_request(SiteUser,
                                                   commented_by_user_id)
        _comment = Comment.objects.create(
            content=content,
            post=post,
            commented_by=commented_by,
            parent_comment=parent_comment,
        )

        return JsonResponse(_comment._to_json())


@method_decorator([csrf_exempt, handle_exception],
                  name='dispatch')
class ThreadsView(CrudView):

    def get(self, request):
        comment_id = request.GET.get('commentId')

        validate_none_empty(comment_id, "Comment Id")

        return JsonResponse(RESPONSE_OK)
