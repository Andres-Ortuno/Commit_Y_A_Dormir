# Colección 'clientes'
class Cliente:
    def __init__(self, nombre, telefono, email):
        self.nombre = nombre
        self.telefono = telefono
        self.email = email

    def toDBCollection(self):
        return {
            'nombre': self.nombre,
            'telefono': self.telefono,
            'email': self.email
        }
