"""
Crea los índices de las colecciones del proyecto.
Ejecutar con:  python crear_indices.py
Se puede correr varias veces: si un índice ya existe, no pasa nada.
"""
from database import dbConnection
from models.notificacion import crear_indices as indices_notificaciones


def crear_indices():
    db = dbConnection()
    indices_notificaciones(db)
    print('Índices creados en: notificaciones (fecha_desc)')


if __name__ == '__main__':
    crear_indices()
