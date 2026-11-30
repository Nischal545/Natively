from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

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
                path("", include("apps.advertisements.urls")),
            ]
        ),
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
