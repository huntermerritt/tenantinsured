from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tenants/', views.tenant_list, name='tenant_list'),
    path('tenants/add/', views.add_tenant, name='add_tenant'),
    path('tenants/<uuid:tenant_id>/', views.tenant_detail, name='tenant_detail'),
    path('tenants/<uuid:tenant_id>/delete/', views.delete_tenant, name='delete_tenant'),
]