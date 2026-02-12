from django.urls import path
from finances import views

urlpatterns = [
    path('', views.Dashboard.as_view(), name='home'),
]