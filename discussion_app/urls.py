from django.urls import path

from . import views

urlpatterns = [
    path('users', views.UsersView.as_view()),
    path('posts', views.PostsView.as_view()),
    path('comments', views.CommentsView.as_view()),
]
