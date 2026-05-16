from django.urls import re_path
from envios import consumers

# Usamos re_path ya que las URLs bajo ws:// no procesan los conversores de tipos como <int:pk> 
websocket_urlpatterns = [
    re_path(r'^ws/encomiendas/$', consumers.EncomiendaConsumer.as_asgi(), name='ws-encomiendas'), 
    re_path(r'^ws/encomiendas/(?P<pk>\d+)/$', consumers.EncomiendaDetalleConsumer.as_asgi(), name='ws-encomienda-detalle'), 
    re_path(r'^ws/dashboard/$', consumers.DashboardConsumer.as_asgi(), name='ws-dashboard'), 
]
