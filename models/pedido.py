# TODO (Andres): modelo de Pedido (colección 'pedidos')
ESTADOS = ['pendiente', 'en preparación', 'entregado']


class Pedido:
    def __init__(self, cliente_id, mesa_id, platos, total, fecha, estado='pendiente'):
        self.cliente_id = cliente_id    # _id de un Cliente (como texto)
        self.mesa_id = mesa_id          # _id de una Mesa (como texto)
        self.platos = platos            # lista de _id de Plato (como texto)
        self.total = total
        self.fecha = fecha
        self.estado = estado

    def toDBCollection(self):
        return {
            'cliente_id': self.cliente_id,
            'mesa_id': self.mesa_id,
            'platos': self.platos,
            'total': self.total,
            'fecha': self.fecha,
            'estado': self.estado
        }
