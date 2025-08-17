from django.urls import path
from . import views

urlpatterns = [
    path('', views.insurance_list, name='insurance_list'),
    path('upload/<uuid:token>/', views.upload_insurance, name='upload_insurance'),
    path('document/<uuid:doc_id>/', views.view_insurance_document, name='view_insurance_document'),
    path('verify/<uuid:doc_id>/', views.verify_insurance, name='verify_insurance'),
    path('unverified/', views.unverified_insurance, name='unverified_insurance'),
    path('expiring/', views.expiring_policies, name='expiring_policies'),
    path('request/<uuid:tenant_id>/', views.create_insurance_request, name='create_insurance_request'),
    path('delete/<uuid:doc_id>/', views.delete_insurance_document, name='delete_insurance_document'),
    path('delete-request/<uuid:doc_id>/', views.delete_insurance_request, name='delete_insurance_request'),
]