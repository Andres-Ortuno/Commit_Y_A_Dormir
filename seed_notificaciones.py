"""
Crea notificaciones de ejemplo para probar la bandeja (paginación y contador).
Ejecutar con:  python seed_notificaciones.py

Se puede correr varias veces: solo reemplaza las notificaciones de ejemplo que creó
antes (las que tienen datos.prueba = true). No toca las notificaciones reales.
"""
from datetime import datetime, timedelta

from bson.objectid import ObjectId

from database import dbConnection
from models.notificacion import ESTADO_CAMBIADO, PEDIDO_CREADO, Notificacion, crear_indices

CANTIDAD = 25
CLIENTES = ['Ana Rojas', 'Luis Mendoza', 'María Quispe']


def seed():
    db = dbConnection()
    crear_indices(db)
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
        documentos.append(Notificacion(tipo, mensaje, pedido_id, datos, leida, fecha).toDBCollection())

    db['notificaciones'].insert_many(documentos)
    sin_leer = sum(1 for d in documentos if not d['leida'])
    print('%d notificaciones de ejemplo creadas (%d sin leer).' % (len(documentos), sin_leer))


if __name__ == '__main__':
    seed()
