# from django.urls import path
# from . import views
# urlpatterns=[
#  path("submit/<int:pk>/",views.submit_claim,name="submit_claim"),
#  path("admin-list/",views.claim_list,name="claim_list"),
#  path("decision/<int:pk>/<str:decision>/",views.claim_decision,name="claim_decision"),
# ]
from django.urls import path
from . import views

urlpatterns = [
    path("submit/<int:pk>/", views.submit_claim, name="submit_claim"),

    path("admin-list/", views.claim_list, name="claim_list"),

    path(
        "item/<uuid:token>/",
        views.item_claims,
        name="item_claims"
    ),

    path(
        "decision/<int:pk>/<str:decision>/",
        views.claim_decision,
        name="claim_decision"
    ),
]