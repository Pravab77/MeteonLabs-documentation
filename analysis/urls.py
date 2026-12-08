
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("health", views.health, name="health"),
    path("events", views.events, name="events"),
    path("analysis", views.analysis, name="analysis"),
]
