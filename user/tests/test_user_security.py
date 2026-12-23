from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

REGISTER_URL = "/api/user/register/"
LOGIN_URL = "/api/user/login/"
ME_URL = "/api/user/me/"
GENRES_URL = "/api/cinema/genres/"


class UserSecurityTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    def test_register_cannot_create_staff_user(self) -> None:
        response = self.client.post(
            REGISTER_URL,
            {"username": "mallory", "password": "secret1", "is_staff": True},
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertFalse(
            get_user_model().objects.get(username="mallory").is_staff
        )

    def test_user_cannot_make_himself_staff(self) -> None:
        user = get_user_model().objects.create_user(
            username="bob", password="secret1"
        )
        self.client.force_authenticate(user)

        response = self.client.patch(ME_URL, {"is_staff": True})

        user.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(user.is_staff)

    def test_token_from_login_gives_access(self) -> None:
        get_user_model().objects.create_user(
            username="bob", password="secret1"
        )
        token = self.client.post(
            LOGIN_URL, {"username": "bob", "password": "secret1"}
        ).data["token"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        me = self.client.get(ME_URL)
        genres = self.client.get(GENRES_URL)
        self.client.credentials(HTTP_AUTHORIZATION="Token wrong")
        wrong = self.client.get(GENRES_URL)

        self.assertEqual(me.data["username"], "bob")
        self.assertEqual(genres.status_code, status.HTTP_200_OK)
        self.assertEqual(wrong.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_new_password_must_be_long_enough(self) -> None:
        user = get_user_model().objects.create_user(
            username="bob", password="secret1"
        )
        self.client.force_authenticate(user)

        response = self.client.patch(ME_URL, {"password": "abcd"})

        user.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertTrue(user.check_password("secret1"))
