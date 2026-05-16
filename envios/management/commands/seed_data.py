from datetime import timedelta, date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from config.choices import EstadoGeneral, TipoDocumento
from clientes.models import Cliente
from rutas.models import Ruta
from envios.models import Empleado, Encomienda, HistorialEstado


class Command(BaseCommand):
    help = "Inserta datos demo en todas las tablas del sistema"

    def handle(self, *args, **options):
        hoy = timezone.now().date()

        self._crear_clientes()
        self._crear_rutas()
        empleados = self._crear_empleados()
        self._crear_encomiendas(empleados, hoy)

        self.stdout.write(self.style.SUCCESS("Seed completado exitosamente"))

    def _crear_clientes(self):
        if Cliente.objects.exists():
            self.stdout.write("  Clientes ya existen, saltando...")
            return

        clientes_data = [
            ("DNI", "12345678", "Juan", "Pérez López", "999111001", "juan.perez@email.com", "Av. La Marina 2340, Lima"),
            ("DNI", "23456789", "María", "García Rodríguez", "999111002", "maria.garcia@email.com", "Jr. Las Flores 456, Arequipa"),
            ("DNI", "34567890", "Carlos", "Mendoza Silva", "999111003", "carlos.mendoza@email.com", "Calle Real 789, Huancayo"),
            ("DNI", "45678901", "Ana", "Torres Vega", "999111004", "ana.torres@email.com", "Av. Sol 321, Cusco"),
            ("RUC", "20123456789", "Pedro", "Huamán Quispe", "999111005", "pedro.huaman@email.com", "Mz G Lt 12, San Martín de Porres, Lima"),
            ("DNI", "56789012", "Luisa", "Fernández Ríos", "999111006", "luisa.fernandez@email.com", "Av. Primavera 654, Trujillo"),
            ("DNI", "67890123", "Roberto", "Gómez Vargas", "999111007", "roberto.gomez@email.com", "Jr. Unión 890, Ica"),
            ("DNI", "78901234", "Diana", "Paredes Castro", "999111008", "diana.paredes@email.com", "Calle Los Olivos 147, Piura"),
        ]

        for tipo, nro, nombres, apellidos, telf, email, direc in clientes_data:
            Cliente.objects.create(
                tipo_doc=tipo, nro_doc=nro, nombres=nombres,
                apellidos=apellidos, telefono=telf, email=email,
                direccion=direc, estado=EstadoGeneral.ACTIVO,
            )

        self.stdout.write(self.style.SUCCESS(f"  {len(clientes_data)} clientes creados"))

    def _crear_rutas(self):
        if Ruta.objects.exists():
            self.stdout.write("  Rutas ya existen, saltando...")
            return

        rutas_data = [
            ("R-001", "Lima", "Arequipa", "Ruta Panamericana Sur", Decimal("25.00"), 5),
            ("R-002", "Lima", "Cusco", "Vía Los Andes - Ruta Central", Decimal("30.00"), 4),
            ("R-003", "Arequipa", "Cusco", "Corredor Interandino Sur", Decimal("20.00"), 3),
            ("R-004", "Lima", "Trujillo", "Panamericana Norte", Decimal("15.00"), 2),
            ("R-005", "Lima", "Ica", "Carretera Panamericana Sur", Decimal("12.00"), 1),
            ("R-006", "Cusco", "Arequipa", "Vía Los Andes - Tramo Sur", Decimal("22.00"), 3),
        ]

        for cod, origen, destino, desc, precio, dias in rutas_data:
            Ruta.objects.create(
                codigo=cod, origen=origen, destino=destino,
                descripcion=desc, precio_base=precio,
                dias_entrega=dias, estado=EstadoGeneral.ACTIVO,
            )

        self.stdout.write(self.style.SUCCESS(f"  {len(rutas_data)} rutas creadas"))

    def _crear_empleados(self):
        if Empleado.objects.exists():
            self.stdout.write("  Empleados ya existen, saltando...")
            return list(Empleado.objects.all())

        ruta1 = Ruta.objects.get(codigo="R-001")
        ruta2 = Ruta.objects.get(codigo="R-002")
        ruta3 = Ruta.objects.get(codigo="R-004")

        emp1 = Empleado.objects.create(
            codigo="EMP-001", nombres="Luis", apellidos="Mendoza Cruz",
            cargo="Supervisor de Logística",
            email="luis.mendoza@empresa.com", telefono="999888001",
            estado=EstadoGeneral.ACTIVO, fecha_ingreso=date(2024, 3, 15),
        )
        emp1.rutas_asignadas.set([ruta1, ruta2, ruta3])

        emp2 = Empleado.objects.create(
            codigo="EMP-002", nombres="Sofía", apellidos="Gutiérrez Paredes",
            cargo="Repartidora",
            email="sofia.gutierrez@empresa.com", telefono="999888002",
            estado=EstadoGeneral.ACTIVO, fecha_ingreso=date(2024, 6, 1),
        )
        emp2.rutas_asignadas.set([ruta1, ruta3])

        emp3 = Empleado.objects.create(
            codigo="EMP-003", nombres="Miguel Ángel", apellidos="Ríos Torres",
            cargo="Administrador de Envíos",
            email="miguel.rios@empresa.com", telefono="999888003",
            estado=EstadoGeneral.ACTIVO, fecha_ingreso=date(2023, 11, 20),
        )
        emp3.rutas_asignadas.set([ruta1, ruta2, ruta3])

        self.stdout.write(self.style.SUCCESS(f"  3 empleados creados"))
        return [emp1, emp2, emp3]

    def _crear_encomiendas(self, empleados, hoy):
        if Encomienda.objects.exists():
            self.stdout.write("  Encomiendas ya existen, saltando...")
            return

        emp1, emp2, emp3 = empleados[:3]
        cliente1 = Cliente.objects.get(nro_doc="12345678")
        cliente2 = Cliente.objects.get(nro_doc="23456789")
        cliente3 = Cliente.objects.get(nro_doc="34567890")
        cliente4 = Cliente.objects.get(nro_doc="45678901")
        cliente5 = Cliente.objects.get(nro_doc="20123456789")
        cliente6 = Cliente.objects.get(nro_doc="56789012")

        ruta1 = Ruta.objects.get(codigo="R-001")
        ruta2 = Ruta.objects.get(codigo="R-002")
        ruta3 = Ruta.objects.get(codigo="R-004")
        ruta4 = Ruta.objects.get(codigo="R-005")

        encomiendas_data = [
            {
                "codigo": "ENC-2026-001", "descripcion": "Documentos legales y contratos firmados",
                "peso_kg": Decimal("0.50"), "volumen_cm3": Decimal("500"),
                "remitente": cliente1, "destinatario": cliente2,
                "ruta": ruta1, "empleado_registro": emp1,
                "estado": "PE", "costo_envio": Decimal("25.00"),
                "fecha_entrega_est": hoy + timedelta(days=5),
                "observaciones": "Fragile - Manejar con cuidado",
            },
            {
                "codigo": "ENC-2026-002", "descripcion": "Equipo de cómputo y accesorios",
                "peso_kg": Decimal("8.50"), "volumen_cm3": Decimal("15000"),
                "remitente": cliente3, "destinatario": cliente4,
                "ruta": ruta2, "empleado_registro": emp1,
                "estado": "TR", "costo_envio": Decimal("38.75"),
                "fecha_entrega_est": hoy + timedelta(days=2),
                "observaciones": "Contiene batería de litio",
            },
            {
                "codigo": "ENC-2026-003", "descripcion": "Muestras textiles para exportación",
                "peso_kg": Decimal("3.20"), "volumen_cm3": Decimal("8000"),
                "remitente": cliente5, "destinatario": cliente6,
                "ruta": ruta3, "empleado_registro": emp3,
                "estado": "DE", "costo_envio": Decimal("15.00"),
                "fecha_entrega_est": hoy - timedelta(days=1),
                "fecha_entrega_real": None,
                "observaciones": "Llegó a destino, pendiente de entrega",
            },
            {
                "codigo": "ENC-2026-004", "descripcion": "Medicamentos y material médico",
                "peso_kg": Decimal("2.00"), "volumen_cm3": Decimal("3000"),
                "remitente": cliente2, "destinatario": cliente1,
                "ruta": ruta1, "empleado_registro": emp2,
                "estado": "EN", "costo_envio": Decimal("25.00"),
                "fecha_entrega_est": hoy - timedelta(days=3),
                "fecha_entrega_real": hoy - timedelta(days=3),
                "observaciones": "Entregado en destino conforme",
            },
            {
                "codigo": "ENC-2026-005", "descripcion": "Repuestos automotrices",
                "peso_kg": Decimal("15.00"), "volumen_cm3": Decimal("25000"),
                "remitente": cliente4, "destinatario": cliente3,
                "ruta": ruta4, "empleado_registro": emp2,
                "estado": "DV", "costo_envio": Decimal("23.75"),
                "fecha_entrega_est": hoy - timedelta(days=7),
                "observaciones": "Destinatario se negó a recibir",
            },
            {
                "codigo": "ENC-2026-006", "descripcion": "Libros y materiales educativos",
                "peso_kg": Decimal("5.00"), "volumen_cm3": Decimal("12000"),
                "remitente": cliente6, "destinatario": cliente5,
                "ruta": ruta3, "empleado_registro": emp3,
                "estado": "TR", "costo_envio": Decimal("15.00"),
                "fecha_entrega_est": hoy + timedelta(days=1),
                "observaciones": "En ruta de distribución",
            },
        ]

        encomiendas = []
        for data in encomiendas_data:
            enc = Encomienda(**data)
            encomiendas.append(enc)

        Encomienda.objects.bulk_create(encomiendas)

        historial_data = [
            ("ENC-2026-001", "", "PE", emp1, "Registro inicial"),
            ("ENC-2026-002", "PE", "TR", emp1, "Recogido en agencia Lima"),
            ("ENC-2026-003", "PE", "TR", emp3, "Despacho desde almacén"),
            ("ENC-2026-003", "TR", "DE", emp3, "Llegó a destino final"),
            ("ENC-2026-004", "PE", "TR", emp2, "En ruta de distribución"),
            ("ENC-2026-004", "TR", "EN", emp2, "Entregado al destinatario"),
            ("ENC-2026-005", "PE", "TR", emp2, "Despacho realizado"),
            ("ENC-2026-005", "TR", "DV", emp2, "Destinatario no disponible, se devuelve"),
            ("ENC-2026-006", "PE", "TR", emp3, "En tránsito a destino"),
        ]

        historiales = []
        fechas_base = hoy - timedelta(days=10)
        for i, (codigo, est_ant, est_nue, emp, obs) in enumerate(historial_data):
            enc = Encomienda.objects.get(codigo=codigo)
            historiales.append(HistorialEstado(
                encomienda=enc, estado_anterior=est_ant,
                estado_nuevo=est_nue, empleado=emp,
                observacion=obs, fecha_cambio=fechas_base + timedelta(days=i),
            ))

        HistorialEstado.objects.bulk_create(historiales)

        self.stdout.write(self.style.SUCCESS(f"  {len(encomiendas_data)} encomiendas creadas"))
        self.stdout.write(self.style.SUCCESS(f"  {len(historial_data)} registros de historial creados"))
