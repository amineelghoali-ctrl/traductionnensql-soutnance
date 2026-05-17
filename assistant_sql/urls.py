from django.urls import path

from .views import home, transform_api, historique, execute_sql


app_name = "assistant_sql"

urlpatterns = [
    path("", home, name="home"),
    path("api/transform/", transform_api, name="transform_api"),
    path("api/execute-sql/", execute_sql, name="execute_sql"),
    path('historique/', historique, name='historique'),
]
