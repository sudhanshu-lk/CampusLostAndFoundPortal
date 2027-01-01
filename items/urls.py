
from django.urls import path
from . import views

urlpatterns = [
    path("report-lost/", views.report_lost, name="report_lost"),

    path("register-found/", views.register_found, name="register_found"),

    path(
        "found/<int:item_id>/edit/",
        views.edit_found_item,
        name="edit_found_item"
    ),

    path(
        "found/<int:pk>/",
        views.found_detail,
        name="found_detail"
    ),

    path(
        "qr/<uuid:token>/",
        views.qr_item_detail,
        name="qr_item_detail"
    ),

    path(
        "found/<int:pk>/print-qr/",
        views.print_qr,
        name="print_qr"
    ),
]
