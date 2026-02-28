from django.shortcuts import render

# Create your views here.

from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer, PostStatsSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer

    @action(detail=True, methods=["get"])
    def stats(self, _request, pk=None):
        post = Post.objects.filter(pk=pk).annotate(
            comments_count=Count("comments", distinct=True),
            likes_count=Count("liked_by", distinct=True),
        ).values("id", "title", "comments_count", "likes_count").first()

        if not post:
            return Response(
                {"detail": "Post not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = PostStatsSerializer(post)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def popular(self, _request):
        posts = Post.objects.annotate(
            comments_count=Count("comments", distinct=True),
            likes_count=Count("liked_by", distinct=True),
        ).values(
            "id", "title", "author_id", "comments_count", "likes_count"
        ).order_by("-likes_count", "-comments_count", "-created_at")[:5]

        return Response(list(posts))


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = CommentSerializer
