"""
Crea notificaciones de ejemplo para probar la bandeja (paginación, filtros y contador).
Ejecutar con:  python seed_notificaciones.py

Opción:  python seed_notificaciones.py --vencidas
  Agrega además 3 notificaciones leídas hace más de 30 días. El índice TTL de MongoDB
  las elimina solo en uno o dos minutos: sirve para mostrar el TTL funcionando.

Se puede correr varias veces: solo reemplaza las notificaciones de ejemplo que creó
antes (las que tienen datos.prueba = true). No toca las notificaciones reales.
"""
import sys
from datetime import datetime, timedelta

from bson.objectid import ObjectId

from database import dbConnection
from models.notificacion import ESTADO_CAMBIADO, PEDIDO_CREADO, Notificacion, crear_indices

CANTIDAD = 25
VENCIDAS = 3
CLIENTES = ['Ana Rojas', 'Luis Mendoza', 'María Quispe']


def seed(con_vencidas=False):
    db = dbConnection()
    crear_indices(db)       # incluye el índice TTL
    db['notificaciones'].delete_many({'datos.prueba': True})

    pedidos = [p['_id'] for p in db['pedidos'].find()]
    ahora = datetime.now()
    documentos = []

    for i in range(CANTIDAD):
        cliente = CLIENTES[i % len(CLIENTES)]
        mesa = i % 4 + 1
        total = 40.0 + i * 5
        pedido_id = pedidos[i % len(pedidos)] if pedidos else ObjectId()
        datos = {'cliente': cliente, 'mesa': mesa, 'total': total}

        if i % 2 == 0:
            tipo = PEDIDO_CREADO
            datos['cantidad_platos'] = i % 5 + 1
            mensaje = 'Nuevo pedido de %s en la mesa %s (total %.2f)' % (cliente, mesa, total)
        else:
            tipo = ESTADO_CAMBIADO
            datos['estado_anterior'] = 'pendiente'
            datos['estado_nuevo'] = 'en preparación'
            mensaje = 'El pedido de %s (mesa %s) pasó de "pendiente" a "en preparación"' % (cliente, mesa)

        datos['prueba'] = True
        leida = (i % 3 == 0)
        fecha = ahora - timedelta(minutes=7 * i)
        fecha_lectura = fecha if leida else None
        documentos.append(Notificacion(tipo, mensaje, pedido_id, datos, leida, fecha,
                                       fecha_lectura).toDBCollection())

    if con_vencidas:
        for i in range(VENCIDAS):
            pedido_id = pedidos[i % len(pedidos)] if pedidos else ObjectId()
            datos = {'cliente': CLIENTES[i % len(CLIENTES)], 'mesa': i + 1, 'total': 50.0, 'prueba': True}
            mensaje = 'Notificación vencida de ejemplo %d (se elimina sola)' % (i + 1)
            documentos.append(Notificacion(PEDIDO_CREADO, mensaje, pedido_id, datos, True,
                                           ahora - timedelta(days=40 + i),
                                           ahora - timedelta(days=31 + i)).toDBCollection())

    db['notificaciones'].insert_many(documentos)
    sin_leer = sum(1 for d in documentos if not d['leida'])
    print('%d notificaciones de ejemplo creadas (%d sin leer).' % (len(documentos), sin_leer))
    if con_vencidas:
        print('%d de ellas están vencidas: el índice TTL las eliminará solo en uno o dos minutos.' % VENCIDAS)


if __name__ == '__main__':
    seed(con_vencidas='--vencidas' in sys.argv)
