from django.urls import path

from .views import home, transform_api
from .views import home, historique


app_name = "assistant_sql"

urlpatterns = [
    path("", home, name="home"),
    path("api/transform/", transform_api, name="transform_api"),
    path('historique/', historique, name='historique'),
]
