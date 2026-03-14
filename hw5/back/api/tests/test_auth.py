from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APITestCase

User = get_user_model()


class AuthAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="antonina",
            email="antonina@example.com",
            password="SuperPass123"
        )

    def test_register_success(self):
        url = reverse("auth-register")
        payload = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "Password123",
            "password_repeat": "Password123",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_register_passwords_must_match(self):
        url = reverse("auth-register")
        payload = {
            "username": "baduser",
            "email": "baduser@example.com",
            "password": "StrongPass123",
            "password_repeat": "WrongPass123",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password_repeat", response.data)

    def test_login_success_returns_tokens(self):
        url = reverse("token_obtain_pair")
        payload = {
            "username": "antonina",
            "password": "SuperPass123",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_login_with_wrong_password_fails(self):
        url = reverse("token_obtain_pair")
        payload = {
            "username": "antonina",
            "password": "WrongPass123",
        }

        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_token_success(self):
        login_url = reverse("token_obtain_pair")
        login_response = self.client.post(
            login_url,
            {"username": "antonina", "password": "SuperPass123"},
            format="json",
        )

        refresh_url = reverse("token_refresh")
        response = self.client.post(
            refresh_url,
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_me_requires_auth(self):
        url = reverse("auth-me")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_returns_current_user(self):
        self.client.force_authenticate(user=self.user)

        url = reverse("auth-me")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["email"], self.user.email)