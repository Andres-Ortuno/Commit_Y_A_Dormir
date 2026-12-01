# Colección 'platos'
CATEGORIAS = ['Entrada', 'Plato fuerte', 'Postre', 'Bebida']


class Plato:
    def __init__(self, nombre, descripcion, precio, categoria, disponible=True):
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.categoria = categoria
        self.disponible = disponible

    def toDBCollection(self):
        return {
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': self.precio,
            'categoria': self.categoria,
            'disponible': self.disponible
        }
