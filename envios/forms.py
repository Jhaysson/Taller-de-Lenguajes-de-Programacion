from django import forms
from .models import Encomienda, Cliente, Ruta

class EncomiendaForm(forms.ModelForm):
    class Meta:
        model = Encomienda
        # Lista completa de campos según el modelo y requerimientos
        fields = [
            'codigo', 'descripcion', 'remitente', 'destinatario', 
            'ruta', 'peso_kg', 'volumen_cm3', 'costo_envio', 'estado'
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Breve descripción del contenido...'}),
            'codigo': forms.TextInput(attrs={'placeholder': 'Ej: ENC-2026-001'}),
            'costo_envio': forms.NumberInput(attrs={'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        super(EncomiendaForm, self).__init__(*args, **kwargs)
        
        # Filtro de Clientes y Rutas Activos (Requerimiento Punto 6)
        if hasattr(Cliente, 'activo'):
            self.fields['remitente'].queryset = Cliente.objects.filter(activo=True)
            self.fields['destinatario'].queryset = Cliente.objects.filter(activo=True)
        
        if hasattr(Ruta, 'activo'):
            self.fields['ruta'].queryset = Ruta.objects.filter(activo=True)

        # Inyección de clases Bootstrap
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})