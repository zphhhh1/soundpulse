from django.urls import path

from . import views

app_name = "music"

urlpatterns = [
    path("", views.index, name="index"),
    path("artists/", views.artist_list, name="artist_list"),
    path("artists/<slug:slug>/", views.artist_detail, name="artist_detail"),
    path("artists/<slug:slug>/subscribe/", views.toggle_subscription, name="toggle_subscription"),
    path("releases/", views.release_list, name="release_list"),
    path("releases/<int:pk>/", views.release_detail, name="release_detail"),
    path("analytics/", views.analytics_dashboard, name="analytics"),
    path("discovery/", views.discovery, name="discovery"),
    path("my-artists/", views.my_artists, name="my_artists"),
]
