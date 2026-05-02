from django.contrib import admin
from django.utils.html import format_html
from .models import Encomienda, Empleado

# --- LIMPIEZA DE NOMBRES ---
# Cambiamos "SIFAD" por un nombre genérico para cumplir con tu requerimiento
admin.site.site_header = "Sistema de Gestión de Encomiendas"
admin.site.index_title = "Panel Administrativo de Envíos"
admin.site.site_title = "Admin Encomiendas"

# --- REGISTRO DE EMPLEADOS ---
# Registramos Empleado aquí para que puedas crear tu perfil con el correo
@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombres', 'apellidos', 'email')
    search_fields = ('nombres', 'apellidos', 'email')

# --- CONFIGURACIÓN DE ENCOMIENDAS ---
@admin.register(Encomienda)
class EncomiendaAdmin(admin.ModelAdmin):
    # Configuración de la lista con colores para los estados
    list_display = ('codigo', 'remitente', 'destinatario', 'ruta', 'colored_status', 'fecha_registro')
    list_filter = ('estado', 'ruta')
    search_fields = ('codigo', 'remitente', 'destinatario')

    def colored_status(self, obj):
        colors = {
            'ENTREGADO': '#198754',  # Verde
            'EN_TRANSITO': '#ffc107', # Amarillo/Naranja
            'RECIBIDO': '#0d6efd',    # Azul
            'RETRASADO': '#dc3545',   # Rojo
        }
        color = colors.get(obj.estado, '#6c757d')
        return format_html(
            '<span style="color: white; background-color: {}; padding: 3px 10px; border-radius: 10px; font-weight: bold;">{}</span>',
            color,
            obj.get_estado_display()
        )
    colored_status.short_description = 'Estado Actual'

    # Organización de los campos en el formulario de edición
    fieldsets = (
        ('Identificación', {
            'fields': ('codigo', 'descripcion', 'estado')
        }),
        ('Participantes', {
            'fields': ('remitente', 'destinatario', 'empleado_registro')
        }),
        ('Logística y Peso', {
            'fields': ('ruta', 'peso_kg', 'volumen_cm3', 'costo_envio')
        }),
        ('Seguimiento Temporal', {
            'fields': ('fecha_entrega_est', 'fecha_entrega_real'),
            'classes': ('collapse',) 
        }),
    )