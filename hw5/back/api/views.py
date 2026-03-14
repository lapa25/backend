from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Post, Comment
from .permissions import IsAuthorOrReadOnly
from .serializers import (PostSerializer, CommentSerializer, PostStatsSerializer, UserRegisterSerializer,
UserSerializer)

User = get_user_model()


class RegisterAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]


class MeAPIView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve", "stats", "popular"]:
            return [IsAuthenticatedOrReadOnly()]
        if self.action in ["create", "like", "unlike"]:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAuthorOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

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
            "id", "title", "author_id", "comments_count", "likes_count", "created_at"
        ).order_by("-likes_count", "-comments_count", "-created_at")[:5]

        return Response(list(posts))

    @action(detail=True, methods=["post"])
    def like(self, request, pk=None):
        post = self.get_object()
        post.liked_by.add(request.user)
        return Response({"detail": "Post liked"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["delete"])
    def unlike(self, request, pk=None):
        post = self.get_object()
        post.liked_by.remove(request.user)
        return Response({"detail": "Post unliked"}, status=status.HTTP_200_OK)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = CommentSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticatedOrReadOnly()]
        if self.action in ["create", "like", "unlike"]:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAuthorOrReadOnly()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=True, methods=["post"])
    def like(self, request, pk=None):
        comment = self.get_object()
        comment.liked_by.add(request.user)
        return Response({"detail": "Comment liked"}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["delete"])
    def unlike(self, request, pk=None):
        comment = self.get_object()
        comment.liked_by.remove(request.user)
        return Response({"detail": "Comment unliked"}, status=status.HTTP_200_OK)