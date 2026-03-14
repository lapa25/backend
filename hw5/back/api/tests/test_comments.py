from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APITestCase

from api.models import Comment, Post

User = get_user_model()


class CommentAPITests(APITestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="tonya",
            email="tonya@example.com",
            password="StrongPass123"
        )
        self.user2 = User.objects.create_user(
            username="danya",
            email="danya@example.com",
            password="StrongPass123"
        )

        self.post = Post.objects.create(
            author=self.user1,
            title="Base post",
            body="Base body"
        )
        self.comment = Comment.objects.create(
            post=self.post,
            author=self.user1,
            text="Base comment"
        )

    def test_comment_list_is_public(self):
        url = reverse("comment-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_comment_detail_is_public(self):
        url = reverse("comment-detail", args=[self.comment.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_comment_requires_auth(self):
        url = reverse("comment-list")
        payload = {
            "post": self.post.id,
            "text": "New comment",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_comment_authenticated_success(self):
        self.client.force_authenticate(user=self.user2)

        initial_count = Comment.objects.count()

        url = reverse("comment-list")
        payload = {
            "post": self.post.id,
            "text": "Created comment",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Comment.objects.count(), initial_count + 1)
        self.assertEqual(Comment.objects.latest("id").author, self.user2)

    def test_create_comment_cannot_spoof_author(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("comment-list")
        payload = {
            "post": self.post.id,
            "author": self.user1.id,
            "text": "Spoofed comment",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_comment = Comment.objects.latest("id")
        self.assertEqual(created_comment.author, self.user2)

    def test_author_can_patch_own_comment(self):
        self.client.force_authenticate(user=self.user1)

        url = reverse("comment-detail", args=[self.comment.id])
        response = self.client.patch(url, {"text": "Updated text"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.comment.refresh_from_db()
        self.assertEqual(self.comment.text, "Updated text")

    def test_non_author_cannot_patch_comment(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("comment-detail", args=[self.comment.id])
        response = self.client.patch(url, {"text": "Hacked text"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_delete_own_comment(self):
        self.client.force_authenticate(user=self.user1)

        url = reverse("comment-detail", args=[self.comment.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Comment.objects.filter(id=self.comment.id).exists())

    def test_non_author_cannot_delete_comment(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("comment-detail", args=[self.comment.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_like_comment_requires_auth(self):
        url = reverse("comment-like", args=[self.comment.id])
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_like_comment(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("comment-like", args=[self.comment.id])
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.comment.liked_by.filter(id=self.user2.id).exists())

    def test_authenticated_user_can_unlike_comment(self):
        self.comment.liked_by.add(self.user2)
        self.client.force_authenticate(user=self.user2)

        url = reverse("comment-unlike", args=[self.comment.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.comment.liked_by.filter(id=self.user2.id).exists())