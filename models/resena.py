from datetime import datetime

from bson.objectid import ObjectId

# Colección 'resenas'
MIN_ESTRELLAS = 1
MAX_ESTRELLAS = 5
MAX_COMENTARIO = 300
MAX_RESPUESTA = 500
MAX_AUTOR = 60


class Resena:
    def __init__(self, plato_id, cliente_id, estrellas, comentario='', fecha=None):
        self.plato_id = plato_id          # ObjectId de un Plato
        self.cliente_id = cliente_id      # ObjectId de un Cliente
        self.estrellas = estrellas
        self.comentario = comentario
        self.fecha = fecha or datetime.now()

    def toDBCollection(self):
        return {
            'plato_id': self.plato_id,
            'cliente_id': self.cliente_id,
            'estrellas': self.estrellas,
            'comentario': self.comentario,
            'fecha': self.fecha,
            'respuestas': []              # hilo embebido, ver Respuesta
        }


class Respuesta:
    """Subdocumento de una reseña. Puede tener sus propias respuestas (2.º nivel)."""

    def __init__(self, autor, texto, fecha=None):
        self.id = ObjectId()              # para poder eliminarla con $pull
        self.autor = autor
        self.texto = texto
        self.fecha = fecha or datetime.now()

    def toDocument(self):
        return {
            '_id': self.id,
            'autor': self.autor,
            'texto': self.texto,
            'fecha': self.fecha
        }
