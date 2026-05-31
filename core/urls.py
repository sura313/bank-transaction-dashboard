from django.contrib import admin
from django.urls import path
from transactions import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('transactions/add/', views.add_transaction, name='add_transaction'),
    path('transactions/export/', views.export_csv, name='export_csv'),
]