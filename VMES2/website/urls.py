from django.urls import path

from . import views

urlpatterns = [
    path("", views.login_view, name="login"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("users/", views.users_view, name="users"),
    path("vehicles/", views.vehicles_view, name="vehicles"),
    path("logs/", views.logs_view, name="logs"),
    path("api/dashboard-stats/", views.api_dashboard_stats, name="api_dashboard_stats"),
    path(
        "api/user-toggle/<int:user_id>/",
        views.user_toggle_status,
        name="user_toggle_status",
    ),
    path("api/vehicle/entry/", views.vehicle_entry, name="vehicle_entry"),
    path("api/vehicle/exit/", views.vehicle_exit, name="vehicle_exit"),
]
