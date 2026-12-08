import math

from flask import Blueprint, render_template, request
from pymongo import DESCENDING

from database import dbConnection
from models.notificacion import POR_PAGINA

notificaciones_bp = Blueprint('notificaciones', __name__, url_prefix='/notificaciones')


def _leer_pagina():
    """Número de página pedido en la URL (?pagina=2). Si no es válido, la primera."""
    texto = request.args.get('pagina', '').strip()
    if texto.isdecimal() and int(texto) >= 1:
        return int(texto)
    return 1


# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@notificaciones_bp.route('/')
def listar():
    """READ: bandeja de notificaciones, las más recientes primero y de 10 en 10 (?pagina=2)."""
    db = dbConnection()
    coleccion = db['notificaciones']

    total = coleccion.count_documents({})
    paginas = max(1, math.ceil(total / POR_PAGINA))
    pagina = min(_leer_pagina(), paginas)    # si piden una página que no existe, la última

    # sort usa el índice fecha_desc; skip y limit traen solo las 10 de esta página
    notificaciones = list(coleccion.find()
                          .sort('fecha', DESCENDING)
                          .skip((pagina - 1) * POR_PAGINA)
                          .limit(POR_PAGINA))

    # Las notificaciones sobreviven a los pedidos: solo se enlaza a los que aún existen
    ids = [n['pedido_id'] for n in notificaciones if n.get('pedido_id')]
    existentes = {p['_id'] for p in db['pedidos'].find({'_id': {'$in': ids}}, {'_id': 1})}
    for n in notificaciones:
        n['pedido_existe'] = n.get('pedido_id') in existentes

    ventana = range(max(1, pagina - 2), min(paginas, pagina + 2) + 1)
    return render_template('notificaciones/lista.html', notificaciones=notificaciones,
                           total=total, pagina=pagina, paginas=paginas, ventana=ventana)
