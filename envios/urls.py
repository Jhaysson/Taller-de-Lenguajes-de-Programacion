from django.urls import path
from . import views

app_name = 'envios'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('listado/', views.EncomiendaListView.as_view(), name='encomienda_list'),
    path('crear/', views.EncomiendaCreateView.as_view(), name='encomienda_create'),
    path('detalle/<int:pk>/', views.EncomiendaDetailView.as_view(), name='encomienda_detail'),
    path('health/', views.health_check, name='health'),
]