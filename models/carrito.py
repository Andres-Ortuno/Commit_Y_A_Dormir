from datetime import datetime

from pymongo import ASCENDING

# Colección 'carritos'
# Un carrito 'activo' por cliente. Se guarda en la base de datos (no en la sesión),
# por eso no se pierde al cerrar el navegador.
ESTADOS = ['activo', 'finalizado']


def calcular_total(items):
    """Suma cantidad x precio de cada plato del carrito."""
    return round(sum(i['cantidad'] * i['precio'] for i in items), 2)


class Carrito:
    def __init__(self, cliente_id, items=None, estado='activo', fecha_actualizacion=None):
        self.cliente_id = cliente_id      # ObjectId de un Cliente
        self.items = items or []          # [{'plato_id', 'nombre', 'precio', 'cantidad'}]
        self.total = calcular_total(self.items)
        self.estado = estado
        self.fecha_actualizacion = fecha_actualizacion or datetime.now()

    def toDBCollection(self):
        return {
            'cliente_id': self.cliente_id,
            'items': self.items,
            'total': self.total,
            'estado': self.estado,
            'fecha_actualizacion': self.fecha_actualizacion
        }


_indices_listos = False


def asegurar_indices(db):
    """Índice único: un solo carrito 'activo' por cliente.

    Es parcial: solo cuenta los carritos activos, así un cliente puede tener
    varios carritos 'finalizado' en su historial. Crearlo de nuevo no hace nada.
    """
    global _indices_listos
    if _indices_listos:
        return
    db['carritos'].create_index(
        [('cliente_id', ASCENDING)],
        unique=True,
        partialFilterExpression={'estado': 'activo'},
        name='unico_carrito_activo_por_cliente'
    )
    _indices_listos = True
