from django.urls import path
from finances import views

app_name = 'finances'
urlpatterns = [
    path('', views.Dashboard.as_view(), name='dashboard'),
    path('create/transaction/<str:transaction_type>/', views.create_transaction, name='create_transaction'),

    path('create/<slug:form_slug>/', views.universal_create_view, name='universal_create'),
    path('trial/', views.TestingGround.as_view(), name='testing_ground'),
]
