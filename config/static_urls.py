from django.urls import path

from portfolio import views

# Directory URLs map to index.html files on a static host.
urlpatterns = [
    path("", views.home, name="home"),
    path("projects/<slug:slug>/docs/", views.documentation, name="docs"),
    path("projects/<slug:slug>/docs/<path:document>/", views.documentation, name="document"),
]
