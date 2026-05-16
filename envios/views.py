from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.utils import timezone
from django.http import JsonResponse
import redis
from django.conf import settings
from .models import Encomienda, Empleado
from .forms import EncomiendaForm

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'envios/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hoy = timezone.now().date()
        context['stats'] = {
            'activas': Encomienda.objects.activas().count(),
            'en_transito': Encomienda.objects.en_transito().count(),
            'con_retraso': Encomienda.objects.con_retraso().count(),
            'entregadas_hoy': Encomienda.objects.filter(
                estado='EN', fecha_entrega_real=hoy
            ).count(),
        }
        return context

class EncomiendaListView(LoginRequiredMixin, ListView):
    model = Encomienda
    template_name = 'envios/encomienda_list.html'
    context_object_name = 'encomiendas'
    paginate_by = 15

    def get_queryset(self):
        queryset = super().get_queryset()
        estado = self.request.GET.get('estado')
        if estado:
            queryset = queryset.filter(estado=estado)
        return queryset.order_by('-fecha_registro')

class EncomiendaCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Encomienda
    form_class = EncomiendaForm
    template_name = 'envios/encomienda_form.html'
    success_url = reverse_lazy('envios:encomienda_list')
    success_message = "¡La encomienda ha sido registrada exitosamente!"

    def form_valid(self, form):
        # Intentamos obtener el empleado de forma directa para evitar esperas
        # Si esto falla, lanzará un error que veremos en el log sin timeout
        email_usuario = self.request.user.email
        empleado = Empleado.objects.filter(email=email_usuario).first()
        
        if empleado:
            form.instance.empleado_registro = empleado
            return super().form_valid(form)
        else:
            form.add_error(None, f"No existe un Empleado con el correo {email_usuario}")
            return self.form_invalid(form)
        
class EncomiendaDetailView(LoginRequiredMixin, DetailView):
    model = Encomienda
    template_name = 'envios/encomienda_detail.html'
    context_object_name = 'encomienda'

def health_check(request):
    estado = {'postgres': False, 'redis': False, 'channels': False}

    try:
        from django.db import connection
        connection.ensure_connection()
        estado['postgres'] = True
    except Exception as e:
        estado['postgres_error'] = str(e)

    try:
        r = redis.from_url(
            settings.REDIS_URL,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        r.ping()
        info = r.info()
        estado['redis'] = True
        estado['redis_memoria'] = info.get('used_memory_human')
        estado['redis_clientes'] = info.get('connected_clients')
        estado['redis_version'] = info.get('redis_version')
    except Exception as e:
        estado['redis_error'] = str(e)

    try:
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        cl = get_channel_layer()
        async_to_sync(cl.group_send)('health_check', {'type': 'health.ping'})
        estado['channels'] = True
    except Exception as e:
        estado['channels_error'] = str(e)

    try:
        r = redis.from_url(settings.REDIS_URL)
        estado['empleados_conectados'] = r.scard('encomiendas:group:encomiendas_global')
    except Exception:
        estado['empleados_conectados'] = None

    todo_ok = all([estado['postgres'], estado['redis'], estado['channels']])
    http_status = 200 if todo_ok else 503
    return JsonResponse(estado, status=http_status)