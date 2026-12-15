from django.urls import path

from cinema.views import (
    GenreListCreateView,
    ActorListCreateView,
    CinemaHallListCreateView,
    MovieListCreateView,
    MovieDetailView,
    MovieSessionListCreateView,
    MovieSessionDetailView,
    OrderListCreateView,
)

urlpatterns = [
    path("genres/", GenreListCreateView.as_view(), name="genre-list"),
    path("actors/", ActorListCreateView.as_view(), name="actor-list"),
    path(
        "cinema_halls/",
        CinemaHallListCreateView.as_view(),
        name="cinemahall-list",
    ),
    path("movies/", MovieListCreateView.as_view(), name="movie-list"),
    path("movies/<int:pk>/", MovieDetailView.as_view(), name="movie-detail"),
    path(
        "movie_sessions/",
        MovieSessionListCreateView.as_view(),
        name="moviesession-list",
    ),
    path(
        "movie_sessions/<int:pk>/",
        MovieSessionDetailView.as_view(),
        name="moviesession-detail",
    ),
    path("orders/", OrderListCreateView.as_view(), name="order-list"),
]

app_name = "cinema"
