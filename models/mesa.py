# TODO (Benjamin): modelo de Mesa (colección 'mesas')
ESTADOS = ['libre', 'ocupada', 'reservada']


class Mesa:
    def __init__(self, numero, capacidad, estado='libre'):
        self.numero = numero
        self.capacidad = capacidad
        self.estado = estado

    def toDBCollection(self):
        return {
            'numero': self.numero,
            'capacidad': self.capacidad,
            'estado': self.estado
        }
