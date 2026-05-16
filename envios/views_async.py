import asyncio
import httpx
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from .models import Encomienda


async def dashboard_stats_async(request):
    if not request.user.is_authenticated:
        return HttpResponse(status=401)

    hoy = timezone.now().date()

    activas, en_transito, con_retraso, entregadas_hoy = await asyncio.gather(
        Encomienda.objects.activas().acount(),
        Encomienda.objects.en_transito().acount(),
        Encomienda.objects.con_retraso().acount(),
        Encomienda.objects.filter(
            estado='EN', fecha_entrega_real=hoy
        ).acount(),
    )

    return JsonResponse({
        'activas': activas,
        'en_transito': en_transito,
        'con_retraso': con_retraso,
        'entregadas_hoy': entregadas_hoy,
    })


async def enviar_notificacion_email(enc, nuevo_estado: str):
    await asyncio.sleep(0.5)
    print(f'Email enviado: {enc.codigo} -> {nuevo_estado}')


async def registrar_en_log_externo(enc, estado: str):
    async with httpx.AsyncClient() as client:
        await client.post(
            'https://logs.empresa.pe/api/encomiendas',
            json={'codigo': enc.codigo, 'estado': estado},
            timeout=3.0
        )


async def cambiar_estado_vista(request, pk: int):
    if not request.user.is_authenticated:
        return HttpResponse(status=401)

    enc = await Encomienda.objects.aget(pk=pk)
    nuevo_estado = request.GET.get('estado')

    if not nuevo_estado:
        return JsonResponse({'error': 'Falta el parametro estado'}, status=400)

    enc.estado = nuevo_estado
    await enc.asave()

    asyncio.create_task(enviar_notificacion_email(enc, nuevo_estado))
    asyncio.create_task(registrar_en_log_externo(enc, nuevo_estado))

    return JsonResponse({'ok': True, 'estado': nuevo_estado})
