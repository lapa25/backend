from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APITestCase

from api.models import Post

User = get_user_model()


class PostAPITests(APITestCase):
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
            title="First post",
            body="Some body text"
        )

    def test_post_list_is_public(self):
        url = reverse("post-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_post_detail_is_public(self):
        url = reverse("post-detail", args=[self.post.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_post_requires_auth(self):
        url = reverse("post-list")
        payload = {
            "title": "New post",
            "body": "New body"
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_post_authenticated_success(self):
        self.client.force_authenticate(user=self.user1)

        initial_count = Post.objects.count()

        url = reverse("post-list")
        payload = {
            "title": "Created post",
            "body": "Created body"
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), initial_count + 1)
        self.assertEqual(Post.objects.latest("id").author, self.user1)

    def test_create_post_cannot_spoof_author(self):
        self.client.force_authenticate(user=self.user1)

        url = reverse("post-list")
        payload = {
            "author": self.user2.id,
            "title": "Spoofed author post",
            "body": "Body"
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_post = Post.objects.latest("id")
        self.assertEqual(created_post.author, self.user1)

    def test_author_can_patch_own_post(self):
        self.client.force_authenticate(user=self.user1)

        url = reverse("post-detail", args=[self.post.id])
        response = self.client.patch(url, {"title": "Updated title"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Updated title")

    def test_non_author_cannot_patch_post(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("post-detail", args=[self.post.id])
        response = self.client.patch(url, {"title": "Hacked title"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_delete_own_post(self):
        self.client.force_authenticate(user=self.user1)

        url = reverse("post-detail", args=[self.post.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(id=self.post.id).exists())

    def test_non_author_cannot_delete_post(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("post-detail", args=[self.post.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_post_stats_returns_200(self):
        url = reverse("post-stats", args=[self.post.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("comments_count", response.data)
        self.assertIn("likes_count", response.data)

    def test_popular_posts_returns_200(self):
        url = reverse("post-popular")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_like_post_requires_auth(self):
        url = reverse("post-like", args=[self.post.id])
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_like_post(self):
        self.client.force_authenticate(user=self.user2)

        url = reverse("post-like", args=[self.post.id])
        response = self.client.post(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.post.liked_by.filter(id=self.user2.id).exists())

    def test_authenticated_user_can_unlike_post(self):
        self.post.liked_by.add(self.user2)
        self.client.force_authenticate(user=self.user2)

        url = reverse("post-unlike", args=[self.post.id])
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.post.liked_by.filter(id=self.user2.id).exists())