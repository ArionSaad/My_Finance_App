from django.urls import path
from . import views

urlpatterns = [
    path("", views.month_table, name="month_table"),
    path("cell/", views.save_cell, name="save_cell"),
]