import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone

class EncomiendaConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope['user'] # Extraído de nuestro Middleware de autenticación 
        if not user.is_authenticated:
            await self.close(code=4001) # Cierre personalizado por falta de autorización 
            return
            
        self.group_name = 'encomiendas_global'
        # Unimos este canal único al grupo común global 
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept() # Confirma y abre la conexión (101 Switching Protocols) 
        
        # Enviamos estadísticas iniciales inmediatamente al conectar 
        stats = await self.get_estadisticas()
        await self.send(text_data=json.dumps({
            'tipo': 'conectado',
            'usuario': user.username,
            'stats': stats,
            'mensaje': f'Bienvenido al canal global, {user.username}'
        }))

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            # Removemos el canal del grupo para evitar fugas de memoria 
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        if not text_data:
            return
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({'tipo': 'error', 'mensaje': 'JSON inválido'}))
            return

        tipo = data.get('tipo')
        if tipo == 'ping':
            await self.send(text_data=json.dumps({'tipo': 'pong'})) # Respuesta de latencia activa 
        elif tipo == 'solicitar_stats':
            stats = await self.get_estadisticas()
            await self.send(text_data=json.dumps({'tipo': 'stats', 'stats': stats}))

    async def encomienda_estado_cambio(self, event):
        # Handler activado por el Channel Layer para empujar el broadcast al cliente 
        await self.send(text_data=json.dumps({
            'tipo': 'estado_cambio',
            'encomienda_id': event['encomienda_id'],
            'codigo': event['codigo'],
            'estado_anterior': event['estado_anterior'],
            'estado_nuevo': event['estado_nuevo'],
            'empleado': event['empleado'],
            'timestamp': event['timestamp']
        }))

    @database_sync_to_async
    def get_estadisticas(self):
        from envios.models import Encomienda
        return {
            'activas': Encomienda.objects.activas().count(),
            'en_transito': Encomienda.objects.en_transito().count(),
            'con_retraso': Encomienda.objects.con_retraso().count(),
        }


class EncomiendaDetalleConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope['user']
        if not user.is_authenticated:
            await self.close(code=4001)
            return

        # Capturamos el parámetro 'pk' definido en la expresión regular de la URL 
        self.enc_pk = self.scope['url_route']['kwargs']['pk']
        self.group_name = f'encomienda_{self.enc_pk}'
        
        existe = await self.enc_existe(self.enc_pk)
        if not existe:
            await self.close(code=4004) # 4004: Recurso no encontrado en el sistema 
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        
        enc_data = await self.get_encomienda(self.enc_pk)
        await self.send(text_data=json.dumps({
            'tipo': 'estado_actual',
            'encomienda': enc_data,
        }))

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        pass # Canal de solo envío y suscripción unidireccional por parte del cliente 

    async def encomienda_estado_cambio(self, event):
        await self.send(text_data=json.dumps({
            'tipo': 'estado_cambio',
            'estado_anterior': event['estado_anterior'],
            'estado_nuevo': event['estado_nuevo'],
            'empleado': event['empleado'],
            'timestamp': event['timestamp'],
        }))

    @database_sync_to_async
    def enc_existe(self, pk):
        from envios.models import Encomienda
        return Encomienda.objects.filter(pk=pk).exists()

    @database_sync_to_async
    def get_encomienda(self, pk):
        from envios.models import Encomienda
        try:
            enc = Encomienda.objects.get(pk=pk)
            return {'id': enc.id, 'codigo': enc.codigo, 'estado': enc.estado}
        except Encomienda.DoesNotExist:
            return None


class DashboardConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope['user']
        if not user.is_authenticated:
            await self.close(code=4001)
            return

        self.group_name = 'dashboard' 
        await self.channel_layer.group_add(self.group_name, self.channel_name) 
        await self.accept() 
        
        stats = await self.get_stats() 
        await self.send(text_data=json.dumps({
            'tipo': 'stats_iniciales', 
            'stats': stats, 
        }))

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name) 

    async def dashboard_actualizar(self, event):
        # Escucha los cambios del modelo e inyecta los contadores refrescados 
        await self.send(text_data=json.dumps({
            'tipo': 'stats_actualizado', 
            'stats': event['stats'], 
        }))

    @database_sync_to_async
    def get_stats(self):
        from envios.models import Encomienda
        hoy = timezone.now().date() 
        return {
            'activas': Encomienda.objects.activas().count(), 
            'en_transito': Encomienda.objects.en_transito().count(), 
            'con_retraso': Encomienda.objects.con_retraso().count(), 
            'entregadas_hoy': Encomienda.objects.filter(estado='EN', fecha_entrega_real=hoy).count(), 
        }
