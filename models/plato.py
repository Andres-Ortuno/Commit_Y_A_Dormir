# Colección 'platos'
# La imagen NO se guarda aquí: está en la colección 'imagenes' (plato_id, tipo, datos).
# Aquí solo se anota si el plato tiene imagen (tiene_imagen) y una versión (imagen_v)
# para que el navegador actualice la foto cuando se cambia.
CATEGORIAS = ['Entrada', 'Plato fuerte', 'Postre', 'Bebida']


class Plato:
    def __init__(self, nombre, descripcion, precio, categoria, disponible=True,
                 tiene_imagen=False, imagen_v=0):
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.categoria = categoria
        self.disponible = disponible
        self.tiene_imagen = tiene_imagen
        self.imagen_v = imagen_v

    def toDBCollection(self):
        return {
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': self.precio,
            'categoria': self.categoria,
            'disponible': self.disponible,
            'tiene_imagen': self.tiene_imagen,
            'imagen_v': self.imagen_v
        }
