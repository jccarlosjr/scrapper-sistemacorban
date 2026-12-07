from django.urls import path
from . import views

urlpatterns = [
    path("scrapper/", views.ScrapperView.as_view(), name="scrapper"),
    path("scrapper-siape/", views.ScrapperSiapeView.as_view(), name="scrapper-siape"),
]
