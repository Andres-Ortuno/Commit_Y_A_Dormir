import math

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.plato import CATEGORIAS, Plato

platos_bp = Blueprint('platos', __name__, url_prefix='/platos')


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
    """Lee y valida el formulario. Devuelve (datos, error); uno de los dos es None."""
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


def _form_desde_request():
    return {
        'nombre': request.form.get('nombre', ''),
        'descripcion': request.form.get('descripcion', ''),
        'categoria': request.form.get('categoria', ''),
        'precio': request.form.get('precio', ''),
        'disponible': request.form.get('disponible') == 'on'
    }


def _mostrar_lista(db, error=None):
    platos = list(db['platos'].find().sort([('categoria', 1), ('nombre', 1)]))
    # Promedio y cantidad de reseñas de cada plato, en una sola consulta
    resumen = {r['_id']: r for r in db['resenas'].aggregate([
        {'$group': {'_id': '$plato_id', 'promedio': {'$avg': '$estrellas'}, 'cantidad': {'$sum': 1}}}
    ])}
    return render_template('platos/lista.html', platos=platos, resumen=resumen,
                           error=error), (409 if error else 200)


def _mostrar_formulario(titulo, accion, form, error=None):
    return render_template('platos/formulario.html', titulo=titulo, accion=accion,
                           form=form, error=error, categorias=CATEGORIAS), (400 if error else 200)


# ---------- Rutas del CRUD ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@platos_bp.route('/')
def listar():
    """READ: lista de platos del menú."""
    return _mostrar_lista(dbConnection())


@platos_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda el plato (POST)."""
    db = dbConnection()
    accion = url_for('platos.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario()
        if error:
            return _mostrar_formulario('Nuevo plato', accion, _form_desde_request(), error)
        db['platos'].insert_one(datos)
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
        if error:
            return _mostrar_formulario('Editar plato', accion, _form_desde_request(), error)
        db['platos'].update_one({'_id': oid}, {'$set': datos})
        return redirect(url_for('platos.listar'))

    form = {
        'nombre': plato.get('nombre', ''),
        'descripcion': plato.get('descripcion', ''),
        'categoria': plato.get('categoria', ''),
        'precio': plato.get('precio', ''),
        'disponible': plato.get('disponible', True)
    }
    return _mostrar_formulario('Editar plato', accion, form)


@platos_bp.route('/<plato_id>/eliminar', methods=['POST'])
def eliminar(plato_id):
    """DELETE: elimina el plato (si ningún pedido lo usa)."""
    db = dbConnection()
    oid = _objectid(plato_id)
    plato = db['platos'].find_one({'_id': oid}) if oid else None
    if plato is None:
        abort(404)

    if db['pedidos'].find_one({'items.plato_id': oid}) is not None:
        return _mostrar_lista(db, 'No se puede eliminar "%s": está en pedidos registrados. '
                              'Márcalo como no disponible.' % plato.get('nombre', ''))

    db['platos'].delete_one({'_id': oid})
    db['resenas'].delete_many({'plato_id': oid})
    return redirect(url_for('platos.listar'))
