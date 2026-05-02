from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from .models import Encomienda, Empleado
from .forms import EncomiendaForm

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'envios/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['activas'] = Encomienda.objects.filter(estado='RECIBIDO').count()
        context['transito'] = Encomienda.objects.filter(estado='EN_TRANSITO').count()
        context['retraso'] = Encomienda.objects.filter(estado='RETRASADO').count()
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