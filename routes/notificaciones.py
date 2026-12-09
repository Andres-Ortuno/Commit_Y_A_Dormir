import math

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for
from pymongo import DESCENDING

from database import dbConnection
from models.notificacion import (DIAS_RETENCION, POR_PAGINA, TIPOS, marcar_leida,
                                 marcar_todas_leidas)

notificaciones_bp = Blueprint('notificaciones', __name__, url_prefix='/notificaciones')

LECTURAS = ['no_leidas', 'leidas']


# ---------- Funciones auxiliares ----------

def _objectid(valor):
    """Convierte un texto en ObjectId. Devuelve None si no es válido."""
    if not valor:
        return None
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


def _leer_pagina():
    """Número de página pedido en la URL (?pagina=2). Si no es válido, la primera."""
    texto = request.args.get('pagina', '').strip()
    if texto.isdecimal() and int(texto) >= 1:
        return int(texto)
    return 1


def _destino():
    """A dónde volver después de marcar como leída: la misma página, con sus filtros.

    Solo se aceptan direcciones de esta misma sección, para no redirigir a sitios externos.
    """
    destino = request.form.get('volver', '')
    if destino.startswith('/notificaciones') and '\n' not in destino and '\r' not in destino:
        return destino
    return url_for('notificaciones.listar')


# ---------- Rutas ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@notificaciones_bp.route('/')
def listar():
    """READ: bandeja, las más recientes primero y de 10 en 10.

    Parámetros opcionales: ?pagina=2, ?tipo=pedido_creado y ?lectura=no_leidas (o leidas).
    """
    db = dbConnection()
    coleccion = db['notificaciones']

    tipo = request.args.get('tipo')
    tipo = tipo if tipo in TIPOS else None
    lectura = request.args.get('lectura')
    lectura = lectura if lectura in LECTURAS else None

    filtro = {}
    if tipo:
        filtro['tipo'] = tipo
    if lectura:
        filtro['leida'] = (lectura == 'leidas')

    total = coleccion.count_documents(filtro)
    total_general = coleccion.count_documents({}) if filtro else total
    paginas = max(1, math.ceil(total / POR_PAGINA))
    pagina = min(_leer_pagina(), paginas)    # si piden una página que no existe, la última

    # sort usa el índice fecha_desc; skip y limit traen solo las 10 de esta página
    notificaciones = list(coleccion.find(filtro)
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
                           total=total, total_general=total_general,
                           pagina=pagina, paginas=paginas, ventana=ventana,
                           tipo=tipo, lectura=lectura, hay_filtro=bool(filtro),
                           dias_retencion=DIAS_RETENCION,
                           volver=request.full_path.rstrip('?'))


@notificaciones_bp.route('/<notificacion_id>/leer', methods=['POST'])
def leer(notificacion_id):
    """UPDATE: marca una notificación como leída y vuelve a la misma página."""
    oid = _objectid(notificacion_id)
    if oid is None:
        abort(404)
    marcar_leida(dbConnection(), oid)
    return redirect(_destino())


@notificaciones_bp.route('/leer-todas', methods=['POST'])
def leer_todas():
    """UPDATE: marca como leídas todas las notificaciones sin leer."""
    marcar_todas_leidas(dbConnection())
    return redirect(_destino())
