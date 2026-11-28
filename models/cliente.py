# TODO (Gonzalo): modelo de Cliente (colección 'clientes')
class Cliente:
    def __init__(self, nombre, telefono, correo):
        self.nombre = nombre
        self.telefono = telefono
        self.correo = correo

    def toDBCollection(self):
        return {
            'nombre': self.nombre,
            'telefono': self.telefono,
            'correo': self.correo
        }
