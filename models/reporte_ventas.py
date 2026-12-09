from datetime import datetime, time, timedelta

from pymongo import ASCENDING, UpdateOne

from models.plato import CATEGORIAS

# Colección 'reportes_ventas' (un documento por día)
#
# Ejemplo de documento:
# {
#   "fecha": ISODate("2026-11-20T00:00:00Z"),      <- día del reporte (medianoche)
#   "total_ventas": 94.0,
#   "cantidad_pedidos": 1,
#   "ticket_promedio": 94.0,                        <- total_ventas / cantidad_pedidos
#   "ventas_por_categoria": {"Entrada": 0.0, "Plato fuerte": 70.0, "Postre": 24.0, "Bebida": 0.0},
#   "actualizado_en": ISODate("2026-12-07T10:15:00Z")
# }
#
# Índices de la colección:
#   fecha_unica -> un solo reporte por día. Hace posible el upsert por fecha
#   y acelera ordenar/filtrar los reportes por día.

MAX_DIAS = 366          # tope de días que se pueden generar de una vez
_indices_listos = False


def crear_indices(db):
    """Crea los índices de 'reportes_ventas'. Si ya existen, no hace nada."""
    db['reportes_ventas'].create_index([('fecha', ASCENDING)], unique=True, name='fecha_unica')


def _dia(campo_fecha='$fecha'):
    """Expresión de MongoDB que convierte una fecha en el texto 'AAAA-MM-DD'."""
    return {'$dateToString': {'format': '%Y-%m-%d', 'date': campo_fecha}}


def pipeline_totales(inicio, fin):
    """$match + $group: total de ventas y cantidad de pedidos de cada día."""
    return [
        {'$match': {'fecha': {'$gte': inicio, '$lt': fin}}},
        {'$group': {
            '_id': _dia(),
            'total_ventas': {'$sum': '$total'},
            'cantidad_pedidos': {'$sum': 1}
        }}
    ]


def pipeline_categorias(inicio, fin):
    """$match + $group: ventas de cada día separadas por categoría de plato."""
    return [
        {'$match': {'fecha': {'$gte': inicio, '$lt': fin}}},
        {'$unwind': '$items'},
        {'$lookup': {'from': 'platos', 'localField': 'items.plato_id',
                     'foreignField': '_id', 'as': 'plato'}},
        {'$group': {
            '_id': {
                'dia': _dia(),
                'categoria': {'$ifNull': [{'$arrayElemAt': ['$plato.categoria', 0]},
                                          'Sin categoría']}
            },
            'ventas': {'$sum': {'$multiply': ['$items.cantidad', '$items.precio_unitario']}}
        }}
    ]


def generar_reportes(db, desde, hasta):
    """Calcula y guarda (upsert por fecha) el reporte de cada día entre desde y hasta.

    desde y hasta son objetos date, ambos incluidos. Los días sin pedidos se guardan
    con todo en cero. Devuelve la cantidad de días guardados.
    """
    global _indices_listos
    if not _indices_listos:          # una sola vez por cada arranque de la app
        crear_indices(db)
        _indices_listos = True

    inicio = datetime.combine(desde, time.min)
    fin = datetime.combine(hasta + timedelta(days=1), time.min)

    totales = {t['_id']: t for t in db['pedidos'].aggregate(pipeline_totales(inicio, fin))}
    por_categoria = {}
    for fila in db['pedidos'].aggregate(pipeline_categorias(inicio, fin)):
        dia = fila['_id']['dia']
        por_categoria.setdefault(dia, {})[fila['_id']['categoria']] = round(fila['ventas'], 2)

    ahora = datetime.now()
    operaciones = []
    dia = desde
    while dia <= hasta:
        t = totales.get(dia.isoformat())
        total = round(t['total_ventas'], 2) if t else 0.0
        cantidad = t['cantidad_pedidos'] if t else 0
        categorias = {c: 0.0 for c in CATEGORIAS}
        categorias.update(por_categoria.get(dia.isoformat(), {}))

        fecha = datetime.combine(dia, time.min)
        operaciones.append(UpdateOne(
            {'fecha': fecha},
            {'$set': {
                'total_ventas': total,
                'cantidad_pedidos': cantidad,
                'ticket_promedio': round(total / cantidad, 2) if cantidad else 0.0,
                'ventas_por_categoria': categorias,
                'actualizado_en': ahora
            }},
            upsert=True))
        dia += timedelta(days=1)

    if operaciones:
        db['reportes_ventas'].bulk_write(operaciones, ordered=False)
    return len(operaciones)
