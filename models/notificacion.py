from datetime import datetime

from pymongo import DESCENDING

# Colección 'notificaciones'
#
# Ejemplo de documento:
# {
#   "tipo": "estado_cambiado",
#   "mensaje": "El pedido de Ana Rojas (mesa 2) pasó de \"pendiente\" a \"en preparación\"",
#   "pedido_id": ObjectId("..."),
#   "leida": false,
#   "fecha": ISODate("2026-12-02T14:30:00Z"),
#   "fecha_lectura": ISODate(...), <- solo existe cuando se marca como leída
#   "datos": {                      <- campos propios de cada tipo
#       "cliente": "Ana Rojas", "mesa": 2, "total": 94.0,
#       "estado_anterior": "pendiente", "estado_nuevo": "en preparación"
#   }
# }

# Índices de la colección:
#   fecha_desc -> fecha de más nueva a más antigua. Sirve para mostrar las
#   notificaciones más recientes primero sin ordenar toda la colección.
#   leidas_ttl -> índice TTL sobre fecha_lectura. MongoDB elimina solo cada
#   notificación 30 días después de la fecha en que se leyó. Las que siguen
#   sin leer no tienen fecha_lectura, así que nunca se eliminan.

PEDIDO_CREADO = 'pedido_creado'
ESTADO_CAMBIADO = 'estado_cambiado'
TIPOS = [PEDIDO_CREADO, ESTADO_CAMBIADO]

POR_PAGINA = 10   # notificaciones que se muestran en cada página de la bandeja
DIAS_RETENCION = 30   # días que se conserva una notificación después de leerla


class Notificacion:
    def __init__(self, tipo, mensaje, pedido_id, datos=None, leida=False, fecha=None, fecha_lectura=None):
        self.tipo = tipo
        self.mensaje = mensaje
        self.pedido_id = pedido_id        # ObjectId del pedido
        self.datos = datos or {}          # campos propios de cada tipo
        self.leida = leida
        self.fecha = fecha or datetime.now()
        self.fecha_lectura = fecha_lectura   # cuándo se leyó (None mientras esté sin leer)

    def toDBCollection(self):
        documento = {
            'tipo': self.tipo,
            'mensaje': self.mensaje,
            'pedido_id': self.pedido_id,
            'leida': self.leida,
            'fecha': self.fecha,
            'datos': self.datos
        }
        if self.fecha_lectura is not None:
            documento['fecha_lectura'] = self.fecha_lectura   # solo existe cuando se leyó
        return documento


_indices_listos = False


def contar_no_leidas(db):
    """Cuántas notificaciones siguen sin leer (es el número del navbar)."""
    return db['notificaciones'].count_documents({'leida': False})


def marcar_leida(db, notificacion_id):
    """Marca UNA notificación como leída (update_one) y guarda cuándo se leyó.

    Solo cambia las que estaban sin leer, así no se pisa la fecha_lectura original.
    Devuelve True si se marcó.
    """
    resultado = db['notificaciones'].update_one(
        {'_id': notificacion_id, 'leida': False},
        {'$set': {'leida': True, 'fecha_lectura': datetime.now()}})
    return resultado.modified_count == 1


def marcar_todas_leidas(db):
    """Marca TODAS las notificaciones sin leer como leídas (update_many).

    Devuelve cuántas se marcaron.
    """
    resultado = db['notificaciones'].update_many(
        {'leida': False},
        {'$set': {'leida': True, 'fecha_lectura': datetime.now()}})
    return resultado.modified_count


def crear_indices(db):
    """Crea los índices de 'notificaciones'. Si ya existen, no hace nada."""
    coleccion = db['notificaciones']
    coleccion.create_index([('fecha', DESCENDING)], name='fecha_desc')
    # Índice TTL: borra cada notificación DIAS_RETENCION días después de fecha_lectura.
    # Las que no tienen fecha_lectura (sin leer) no se borran nunca.
    coleccion.create_index('fecha_lectura', name='leidas_ttl',
                           expireAfterSeconds=DIAS_RETENCION * 24 * 60 * 60)


def registrar_notificacion(db, tipo, mensaje, pedido_id, datos=None):
    """Guarda una notificación nueva (sin leer) y devuelve su _id."""
    global _indices_listos
    if not _indices_listos:          # una sola vez por cada arranque de la app
        crear_indices(db)
        _indices_listos = True

    notificacion = Notificacion(tipo, mensaje, pedido_id, datos)
    return db['notificaciones'].insert_one(notificacion.toDBCollection()).inserted_id


def notificar_pedido(db, tipo, pedido_id, pedido, estado_anterior=None):
    """Crea la notificación de un pedido.

    tipo: PEDIDO_CREADO o ESTADO_CAMBIADO.
    pedido: documento del pedido (necesita cliente_id, mesa_id, items, total y estado).
    estado_anterior: solo se usa en ESTADO_CAMBIADO.

    Guarda una copia del cliente, la mesa y el total, para que el historial siga
    siendo legible aunque el pedido o el cliente se eliminen después.
    """
    cliente = db['clientes'].find_one({'_id': pedido['cliente_id']}) or {}
    mesa = db['mesas'].find_one({'_id': pedido['mesa_id']}) or {}
    nombre = cliente.get('nombre', '(cliente eliminado)')
    numero = mesa.get('numero', '?')
    total = pedido.get('total') or 0

    datos = {'cliente': nombre, 'mesa': numero, 'total': total}

    if tipo == PEDIDO_CREADO:
        datos['cantidad_platos'] = sum(i.get('cantidad', 0) for i in pedido.get('items', []))
        mensaje = 'Nuevo pedido de %s en la mesa %s (total %.2f)' % (nombre, numero, total)
    else:
        datos['estado_anterior'] = estado_anterior
        datos['estado_nuevo'] = pedido.get('estado')
        mensaje = 'El pedido de %s (mesa %s) pasó de "%s" a "%s"' % (
            nombre, numero, estado_anterior, pedido.get('estado'))

    return registrar_notificacion(db, tipo, mensaje, pedido_id, datos)
