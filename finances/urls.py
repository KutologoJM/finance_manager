from django.urls import path
from finances import views

app_name = 'finances'
urlpatterns = [
    path('', views.Dashboard.as_view(), name='home'),
    path('transaction/create/<str:transaction_type>/', views.create_transaction, name='create_transaction'),
    path('transaction/success/', views.successful_transaction, name='successful_transaction'),
]
