from django.urls import path

from portfolio import views

urlpatterns = [
    path("", views.home, name="home"),
    path("projects/<slug:slug>/docs/", views.documentation, name="docs"),
    path("projects/<slug:slug>/docs/<path:document>", views.documentation, name="document"),
]
