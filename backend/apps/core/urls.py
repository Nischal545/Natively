from django.urls import path
from .views import HealthCheckView, PublicConfigView, AdminSystemConfigView

app_name = "core"

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health_check"),
    path("config/public/", PublicConfigView.as_view(), name="public_config"),
    path("admin/config/", AdminSystemConfigView.as_view(), name="admin_system_config"),
]
