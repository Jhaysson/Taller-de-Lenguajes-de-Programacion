from django.urls import path
from . import views

app_name = 'envios'

urlpatterns = [
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('listado/', views.EncomiendaListView.as_view(), name='encomienda_list'),
    path('crear/', views.EncomiendaCreateView.as_view(), name='encomienda_create'),
    # Esta es la ruta que permite ver el detalle por ID
    path('detalle/<int:pk>/', views.EncomiendaDetailView.as_view(), name='encomienda_detail'),
]