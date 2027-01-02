from django.urls import path
from . import views

urlpatterns = [
    path("", views.login_view, name="login"), 
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("student/", views.student_dashboard, name="student_dashboard"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path(
    "restore-database/",
    views.restore_database,
    name="restore_database"
),
]
