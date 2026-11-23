from django.contrib import admin
from django.urls import path, include

handler404 = "apps.core.views.custom_404_view"
handler500 = "apps.core.views.custom_500_view"

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/v1/",
        include(
            [
                path("", include("apps.core.urls")),
                path("", include("apps.users.urls")),
                path("", include("apps.dictionary.urls")),
                path("", include("apps.learning.urls")),
            ]
        ),
    ),
]
