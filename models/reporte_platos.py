from datetime import datetime

# Colección 'reportes_platos'
#
# Guarda UN solo documento (_id "ultimo") con el último resultado generado.
# Cada vez que se actualiza el tablero, ese documento se reemplaza (upsert).
#
# Ejemplo de documento:
# {
#   "_id": "ultimo",
#   "top_platos": [                                  <- los 5 platos más vendidos
#       {"plato_id": ObjectId("..."), "nombre": "Silpancho", "cantidad": 2, "ingresos": 70.0}
#   ],
#   "ventas_por_hora": [                             <- las 24 horas del día (0 a 23)
#       {"hora": 13, "pedidos": 1, "ingresos": 94.0}
#   ],
#   "generado_en": ISODate("2026-12-07T10:15:00Z")
# }

ID_REPORTE = 'ultimo'
TOP = 5


def pipeline_top_platos():
    """$unwind de los ítems + $group por plato + $sort + $limit: el top 5 por cantidad vendida."""
    return [
        {'$unwind': '$items'},
        {'$group': {
            '_id': '$items.plato_id',
            'cantidad': {'$sum': '$items.cantidad'},
            'ingresos': {'$sum': {'$multiply': ['$items.cantidad', '$items.precio_unitario']}}
        }},
        # Si dos platos empatan en cantidad, va primero el que más ingresos dejó
        {'$sort': {'cantidad': -1, 'ingresos': -1, '_id': 1}},
        {'$limit': TOP},
        {'$lookup': {'from': 'platos', 'localField': '_id',
                     'foreignField': '_id', 'as': 'plato'}}
    ]


def pipeline_horas():
    """$group por la hora del pedido ($hour): cantidad de pedidos e ingresos de cada hora."""
    return [
        {'$group': {
            '_id': {'$hour': '$fecha'},
            'pedidos': {'$sum': 1},
            'ingresos': {'$sum': '$total'}
        }},
        {'$sort': {'_id': 1}}
    ]


def generar_reporte_platos(db):
    """Calcula el top 5 de platos y las ventas por hora, y los guarda en 'reportes_platos'.

    Se cuentan todos los pedidos, sin importar su estado. Si no hay pedidos, el top queda
    vacío y las 24 horas en cero. Devuelve el documento guardado.
    """
    top = []
    for fila in db['pedidos'].aggregate(pipeline_top_platos()):
        nombre = fila['plato'][0].get('nombre', '?') if fila.get('plato') else '(plato eliminado)'
        top.append({'plato_id': fila['_id'], 'nombre': nombre,
                    'cantidad': fila['cantidad'], 'ingresos': round(fila['ingresos'], 2)})

    por_hora = {f['_id']: f for f in db['pedidos'].aggregate(pipeline_horas())}
    horas = []
    for hora in range(24):               # las 24 horas siempre aparecen, aunque estén en cero
        f = por_hora.get(hora)
        horas.append({'hora': hora,
                      'pedidos': f['pedidos'] if f else 0,
                      'ingresos': round(f['ingresos'], 2) if f else 0.0})

    documento = {'_id': ID_REPORTE, 'top_platos': top, 'ventas_por_hora': horas,
                 'generado_en': datetime.now()}
    db['reportes_platos'].replace_one({'_id': ID_REPORTE}, documento, upsert=True)
    return documento
