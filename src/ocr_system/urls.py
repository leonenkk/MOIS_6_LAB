from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.operator_dashboard, name='operator_dashboard'),
    path('upload/', views.upload_image, name='upload_image'),
    path('result/<int:result_id>/', views.result_detail, name='result_detail'),
    path('analytics/', views.analyst_dashboard, name='analyst_dashboard'),
]