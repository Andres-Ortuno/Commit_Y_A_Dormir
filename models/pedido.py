from datetime import datetime

# Colección 'pedidos'
ESTADOS = ['pendiente', 'en preparación', 'entregado']


def calcular_total(items):
    """Suma cantidad x precio_unitario de cada plato del pedido."""
    return round(sum(i['cantidad'] * i['precio_unitario'] for i in items), 2)


class Pedido:
    def __init__(self, cliente_id, mesa_id, items, estado='pendiente', fecha=None):
        self.cliente_id = cliente_id      # ObjectId de un Cliente
        self.mesa_id = mesa_id            # ObjectId de una Mesa
        self.items = items                # [{'plato_id', 'cantidad', 'precio_unitario'}]
        self.total = calcular_total(items)
        self.estado = estado
        self.fecha = fecha or datetime.now()

    def toDBCollection(self):
        return {
            'cliente_id': self.cliente_id,
            'mesa_id': self.mesa_id,
            'items': self.items,
            'total': self.total,
            'estado': self.estado,
            'fecha': self.fecha
        }
