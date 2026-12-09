import math
import time

from bson.binary import Binary
from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, Response, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.plato import CATEGORIAS, Plato
from utils import en_rango, leer_rango, normalizar

platos_bp = Blueprint('platos', __name__, url_prefix='/platos')

MAX_IMAGEN = 2 * 1024 * 1024   # 2 MB


# ---------- Funciones auxiliares ----------

def _objectid(valor):
    """Convierte un texto en ObjectId. Devuelve None si no es válido."""
    if not valor:
        return None
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


def _leer_formulario():
    """Lee y valida los datos del plato. Devuelve (datos, error); uno de los dos es None."""
    nombre = request.form.get('nombre', '').strip()
    descripcion = request.form.get('descripcion', '').strip()   # opcional
    categoria = request.form.get('categoria', '').strip()
    precio_txt = request.form.get('precio', '').strip().replace(',', '.')
    disponible = request.form.get('disponible') == 'on'

    if not nombre or not categoria or not precio_txt:
        return None, 'Completa el nombre, la categoría y el precio.'

    try:
        precio = float(precio_txt)
    except ValueError:
        return None, 'El precio debe ser un número.'
    if not math.isfinite(precio) or precio <= 0:
        return None, 'El precio debe ser mayor que 0.'

    return Plato(nombre, descripcion, round(precio, 2), categoria, disponible).toDBCollection(), None


def _tipo_imagen(datos):
    """Detecta el formato mirando los primeros bytes del archivo (no el nombre)."""
    if datos.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    if datos.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if datos[:6] in (b'GIF87a', b'GIF89a'):
        return 'image/gif'
    if datos[:4] == b'RIFF' and datos[8:12] == b'WEBP':
        return 'image/webp'
    return None


def _leer_imagen():
    """Lee la imagen del formulario. Devuelve (datos, tipo, error).

    Si no se subió ningún archivo devuelve (None, None, None).
    """
    archivo = request.files.get('imagen')
    if archivo is None or archivo.filename == '':
        return None, None, None
    datos = archivo.read(MAX_IMAGEN + 1)
    if len(datos) > MAX_IMAGEN:
        return None, None, 'La imagen pesa más de 2 MB.'
    tipo = _tipo_imagen(datos)
    if tipo is None:
        return None, None, 'La imagen debe ser JPG, PNG, GIF o WEBP.'
    return datos, tipo, None


def _guardar_imagen(db, plato_id, datos, tipo):
    """Guarda la imagen en la colección 'imagenes' (reemplaza la anterior si había)."""
    db['imagenes'].delete_many({'plato_id': plato_id})
    db['imagenes'].insert_one({'plato_id': plato_id, 'tipo': tipo, 'datos': Binary(datos)})


def _form_desde_request():
    return {
        'nombre': request.form.get('nombre', ''),
        'descripcion': request.form.get('descripcion', ''),
        'categoria': request.form.get('categoria', ''),
        'precio': request.form.get('precio', ''),
        'disponible': request.form.get('disponible') == 'on'
    }


def _mostrar_lista(db):
    q = request.args.get('q', '').strip()
    minimo, maximo, avisos = leer_rango(request.args.get('precio_min', '').strip(),
                                        request.args.get('precio_max', '').strip(), 'precio')
    platos = list(db['platos'].find().sort([('categoria', 1), ('nombre', 1)]))
    total = len(platos)

    if q:
        platos = [p for p in platos if normalizar(q) in normalizar(p.get('nombre', ''))]
    platos = [p for p in platos if en_rango(p.get('precio'), minimo, maximo)]

    filtros = {'q': q,
               'precio_min': request.args.get('precio_min', '').strip(),
               'precio_max': request.args.get('precio_max', '').strip()}
    hay_filtro = bool(q or minimo is not None or maximo is not None)
    # Promedio y cantidad de reseñas de cada plato, en una sola consulta
    resumen = {r['_id']: r for r in db['resenas'].aggregate([
        {'$group': {'_id': '$plato_id', 'promedio': {'$avg': '$estrellas'}, 'cantidad': {'$sum': 1}}}
    ])}
    return render_template('platos/lista.html', platos=platos, total=total, resumen=resumen,
                           filtros=filtros, avisos=avisos, hay_filtro=hay_filtro)


def _mostrar_formulario(titulo, accion, form, error=None, plato=None):
    return render_template('platos/formulario.html', titulo=titulo, accion=accion, form=form,
                           error=error, plato=plato, categorias=CATEGORIAS), (400 if error else 200)


# ---------- Rutas del CRUD ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@platos_bp.route('/')
def listar():
    """READ: lista del menú, con búsqueda por nombre y rango de precio."""
    return _mostrar_lista(dbConnection())


@platos_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda el plato con su imagen (POST)."""
    db = dbConnection()
    accion = url_for('platos.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario()
        imagen, tipo, error_imagen = _leer_imagen()
        error = error or error_imagen
        if error:
            return _mostrar_formulario('Nuevo plato', accion, _form_desde_request(), error)

        if imagen is not None:
            datos['tiene_imagen'] = True
            datos['imagen_v'] = int(time.time())
        plato_id = db['platos'].insert_one(datos).inserted_id
        if imagen is not None:
            _guardar_imagen(db, plato_id, imagen, tipo)
        return redirect(url_for('platos.listar'))

    form = {'nombre': '', 'descripcion': '', 'categoria': '', 'precio': '', 'disponible': True}
    return _mostrar_formulario('Nuevo plato', accion, form)


@platos_bp.route('/<plato_id>/editar', methods=['GET', 'POST'])
def editar(plato_id):
    """UPDATE: muestra el formulario con los datos (GET) y los actualiza (POST)."""
    db = dbConnection()
    oid = _objectid(plato_id)
    plato = db['platos'].find_one({'_id': oid}) if oid else None
    if plato is None:
        abort(404)

    accion = url_for('platos.editar', plato_id=plato_id)

    if request.method == 'POST':
        datos, error = _leer_formulario()
        imagen, tipo, error_imagen = _leer_imagen()
        error = error or error_imagen
        if error:
            return _mostrar_formulario('Editar plato', accion, _form_desde_request(), error, plato)

        # Por defecto se conserva la imagen que ya tenía
        datos['tiene_imagen'] = plato.get('tiene_imagen', False)
        datos['imagen_v'] = plato.get('imagen_v', 0)
        if imagen is not None:
            datos['tiene_imagen'] = True
            datos['imagen_v'] = int(time.time())
            _guardar_imagen(db, oid, imagen, tipo)
        elif request.form.get('quitar_imagen') == 'on':
            datos['tiene_imagen'] = False
            datos['imagen_v'] = 0
            db['imagenes'].delete_many({'plato_id': oid})

        db['platos'].update_one({'_id': oid}, {'$set': datos})
        return redirect(url_for('platos.listar'))

    form = {
        'nombre': plato.get('nombre', ''),
        'descripcion': plato.get('descripcion', ''),
        'categoria': plato.get('categoria', ''),
        'precio': plato.get('precio', ''),
        'disponible': plato.get('disponible', True)
    }
    return _mostrar_formulario('Editar plato', accion, form, plato=plato)


@platos_bp.route('/<plato_id>/imagen')
def imagen(plato_id):
    """Devuelve la imagen del plato (la lee de la colección 'imagenes')."""
    oid = _objectid(plato_id)
    doc = dbConnection()['imagenes'].find_one({'plato_id': oid}) if oid else None
    if doc is None:
        abort(404)
    return Response(bytes(doc['datos']), mimetype=doc.get('tipo', 'application/octet-stream'),
                    headers={'Cache-Control': 'public, max-age=86400',
                             'X-Content-Type-Options': 'nosniff'})


@platos_bp.route('/<plato_id>/eliminar', methods=['GET', 'POST'])
def eliminar(plato_id):
    """DELETE: GET muestra la confirmación y POST elimina (si ningún pedido usa el plato)."""
    db = dbConnection()
    oid = _objectid(plato_id)
    plato = db['platos'].find_one({'_id': oid}) if oid else None
    if plato is None:
        abort(404)

    nombre = plato.get('nombre', '')
    bloqueo = None
    if db['pedidos'].find_one({'items.plato_id': oid}) is not None:
        bloqueo = 'No se puede eliminar "%s": está en pedidos registrados. Puedes marcarlo como no disponible.' % nombre

    if request.method == 'POST' and bloqueo is None:
        db['platos'].delete_one({'_id': oid})
        db['imagenes'].delete_many({'plato_id': oid})
        db['resenas'].delete_many({'plato_id': oid})
        return redirect(url_for('platos.listar'))

    return render_template('confirmar_eliminar.html', titulo='Eliminar plato',
                           pregunta='¿Seguro que quieres eliminar "%s"?' % nombre,
                           detalles=['Categoría: %s' % plato.get('categoria', ''),
                                     'Precio: %s' % plato.get('precio', '')],
                           bloqueo=bloqueo,
                           accion=url_for('platos.eliminar', plato_id=plato_id),
                           volver=url_for('platos.listar')), (409 if bloqueo and request.method == 'POST' else 200)
