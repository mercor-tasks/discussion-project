from django.db import models
from django.forms import model_to_dict
from django.utils import timezone

VOTE_WEIGHT_CHOICES = [
    (1, 1),
    (-1, -1),
]


class SerializableModel:

    def _to_json(self):
        return model_to_dict(self)


class SiteUser(models.Model, SerializableModel):
    username = models.CharField(max_length=128, unique=True)
    email = models.EmailField(max_length=256, unique=True)
    password = models.CharField(max_length=256)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.username

    def _to_json(self):
        return {
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at,
        }


class Post(models.Model):
    content = models.TextField()
    posted_by = models.ForeignKey(SiteUser,
                                  on_delete=models.CASCADE,
                                  related_name='posts')
    posted_at = models.DateTimeField(default=timezone.now)

    def _to_json(self):
        return {
            'content': self.content,
            'to': self.posted_by.username,
            'posted_at': self.posted_at,
        }


class Comment(models.Model):
    content = models.TextField()
    post = models.ForeignKey(Post,
                             on_delete=models.CASCADE,
                             related_name='comments')
    commented_by = models.ForeignKey(SiteUser,
                                     on_delete=models.CASCADE,
                                     related_name='comments')
    parent_comment = models.ForeignKey('Comment',
                                       on_delete=models.CASCADE,
                                       related_name='direct_children',
                                       null=True,
                                       blank=True)
    is_deleted_by_user = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def _to_json(self):
        if self.is_deleted_by_user:
            return {}

        return {
            'content': self.content,
            'commentor': self.commented_by.username,
            'post': self.post.id,
            'parent_comment': self.parent_comment.id if self.parent_comment else None,
            'created_at': self.created_at,
        }


class PostVote(models.Model):
    vote_weight = models.IntegerField(choices=VOTE_WEIGHT_CHOICES)
    post = models.ForeignKey(Post,
                             on_delete=models.CASCADE,
                             related_name='votes',)
    voted_by = models.ForeignKey(SiteUser,
                                 on_delete=models.CASCADE,
                                 related_name='post_votes')

    def _to_json(self):
        return {
            'vote_type': 'up' if self.vote_weight == 1 else 'down',
            'voted_by': self.voted_by.username,
            'post': self.post.content,
        }


class CommentVote(models.Model):
    vote_weight = models.IntegerField(choices=VOTE_WEIGHT_CHOICES)
    comment = models.ForeignKey(Comment,
                                on_delete=models.CASCADE,
                                related_name='votes',)
    voted_by = models.ForeignKey(SiteUser,
                                 on_delete=models.CASCADE,
                                 related_name='comment_votes')

    def _to_json(self):
        return {
            'vote_type': 'up' if self.vote_weight == 1 else 'down',
            'voted_by': self.voted_by.username,
            'comment': self.comment.content,
        }
