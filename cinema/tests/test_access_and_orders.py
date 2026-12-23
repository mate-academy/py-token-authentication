import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from cinema.models import CinemaHall, Movie, MovieSession, Order, Ticket

ORDERS_URL = "/api/cinema/orders/"
SESSIONS_URL = "/api/cinema/movie_sessions/"


class OrderAccessTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            username="bob", password="secret1"
        )
        self.other_user = get_user_model().objects.create_user(
            username="eve", password="secret1"
        )
        self.movie = Movie.objects.create(
            title="Up", description="House", duration=96
        )
        self.hall = CinemaHall.objects.create(
            name="Green", rows=5, seats_in_row=6
        )
        self.show_time = timezone.make_aware(
            datetime.datetime(2026, 1, 2, 18)
        )
        self.session = MovieSession.objects.create(
            show_time=self.show_time, movie=self.movie, cinema_hall=self.hall
        )

    def order_payload(self, row: int, seat: int) -> dict:
        return {
            "tickets": [
                {"row": row, "seat": seat, "movie_session": self.session.id}
            ]
        }

    def test_regular_user_can_create_order(self) -> None:
        self.client.force_authenticate(self.user)

        response = self.client.post(
            ORDERS_URL, self.order_payload(2, 3), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        order = Order.objects.get(id=response.data["id"])
        self.assertEqual(order.user, self.user)
        self.assertEqual(
            list(order.tickets.values_list("row", "seat")), [(2, 3)]
        )

    def test_ticket_outside_hall_is_rejected(self) -> None:
        self.client.force_authenticate(self.user)

        response = self.client.post(
            ORDERS_URL, self.order_payload(6, 1), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("row", response.data["tickets"][0])
        self.assertEqual(Order.objects.count(), 0)

    def test_anonymous_user_cannot_order(self) -> None:
        response = self.client.post(
            ORDERS_URL, self.order_payload(1, 1), format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Order.objects.count(), 0)

    def test_user_sees_only_own_orders(self) -> None:
        own_order = Order.objects.create(user=self.user)
        Ticket.objects.create(
            order=own_order, movie_session=self.session, row=1, seat=1
        )
        other_order = Order.objects.create(user=self.other_user)
        Ticket.objects.create(
            order=other_order, movie_session=self.session, row=1, seat=2
        )
        self.client.force_authenticate(self.user)

        response = self.client.get(ORDERS_URL)

        self.assertEqual(
            [order["id"] for order in response.data["results"]],
            [own_order.id],
        )

    def test_movie_session_list_shows_new_sessions(self) -> None:
        self.client.force_authenticate(self.user)

        first = self.client.get(SESSIONS_URL)
        MovieSession.objects.create(
            show_time=self.show_time, movie=self.movie, cinema_hall=self.hall
        )
        second = self.client.get(SESSIONS_URL)

        self.assertEqual(len(first.data), 1)
        self.assertEqual(len(second.data), 2)

    def test_admin_cannot_delete_genres_actors_halls_and_movies(self) -> None:
        admin = get_user_model().objects.create_user(
            username="admin", password="secret1", is_staff=True
        )
        self.client.force_authenticate(admin)
        urls = (
            "/api/cinema/genres/1/",
            "/api/cinema/actors/1/",
            "/api/cinema/cinema_halls/1/",
            f"/api/cinema/movies/{self.movie.id}/",
        )

        for url in urls:
            with self.subTest(url):
                response = self.client.delete(url)
                self.assertIn(
                    response.status_code,
                    (
                        status.HTTP_404_NOT_FOUND,
                        status.HTTP_405_METHOD_NOT_ALLOWED,
                    ),
                )
        self.assertTrue(Movie.objects.filter(id=self.movie.id).exists())
