from django.contrib import admin
from django.urls import path, include
from blog import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.index, name="index"),  # home page
    path("post/<int:post_id>/", views.post_detail, name="blog_detail"),  # view a post
    path("post/new/", views.post_form, name="post_form"),  # add new post
    path(
        "accounts/", include("django.contrib.auth.urls")
    ),  # 🔑 Add this for Authentication
    path("accounts/register/", views.register, name="register"),
    path("accounts/profile/", views.profile, name="profile"),
    path("/contact", views.contact, name="contact"),
    path("post/<int:post_id>/edit/", views.edit_post, name="edit_post"),
    path("post/<int:post_id>/delete/", views.delete_post, name="delete_post"),
    path("post/<int:post_id>/like/", views.toggle_like, name="toggle_like"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
