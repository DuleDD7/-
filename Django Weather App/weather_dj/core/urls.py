from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path("refresh/<city>/", views.refresh_city, name="refresh"),
    path("history/<city>/", views.history, name="history"),
]
