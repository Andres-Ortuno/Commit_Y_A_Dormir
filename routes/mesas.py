from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.mesa import ESTADOS, Mesa

mesas_bp = Blueprint('mesas', __name__, url_prefix='/mesas')

CAMPOS = ('numero', 'capacidad', 'estado')


# ---------- Funciones auxiliares ----------

def _objectid(valor):
    """Convierte un texto en ObjectId. Devuelve None si no es válido."""
    if not valor:
        return None
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


def _leer_formulario(db, actual_id=None):
    """Lee y valida el formulario. Devuelve (datos, error); uno de los dos es None."""
    numero_txt = request.form.get('numero', '').strip()
    capacidad_txt = request.form.get('capacidad', '').strip()
    estado = request.form.get('estado', '')

    if not numero_txt or not capacidad_txt or not estado:
        return None, 'Completa todos los campos.'
    if not numero_txt.isdecimal() or int(numero_txt) < 1:
        return None, 'El número de mesa debe ser un entero mayor que 0.'
    if not capacidad_txt.isdecimal() or not 1 <= int(capacidad_txt) <= 50:
        return None, 'La capacidad debe ser un entero entre 1 y 50.'
    if estado not in ESTADOS:
        return None, 'Elige un estado de la lista.'

    numero = int(numero_txt)
    repetida = db['mesas'].find_one({'numero': numero})
    if repetida is not None and repetida['_id'] != actual_id:
        return None, 'Ya existe la mesa %d.' % numero

    return Mesa(numero, int(capacidad_txt), estado).toDBCollection(), None


def _mostrar_lista(db, error=None):
    mesas = list(db['mesas'].find().sort('numero', 1))
    return render_template('mesas/lista.html', mesas=mesas, error=error), (409 if error else 200)


def _mostrar_formulario(titulo, accion, form, error=None):
    return render_template('mesas/formulario.html', titulo=titulo, accion=accion,
                           form=form, error=error, estados=ESTADOS), (400 if error else 200)


# ---------- Rutas del CRUD ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@mesas_bp.route('/')
def listar():
    """READ: lista de mesas."""
    return _mostrar_lista(dbConnection())


@mesas_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda la mesa (POST)."""
    db = dbConnection()
    accion = url_for('mesas.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario(db)
        if error:
            form = {c: request.form.get(c, '') for c in CAMPOS}
            return _mostrar_formulario('Nueva mesa', accion, form, error)
        db['mesas'].insert_one(datos)
        return redirect(url_for('mesas.listar'))

    return _mostrar_formulario('Nueva mesa', accion, {'numero': '', 'capacidad': '', 'estado': 'libre'})


@mesas_bp.route('/<mesa_id>/editar', methods=['GET', 'POST'])
def editar(mesa_id):
    """UPDATE: muestra el formulario con los datos (GET) y los actualiza (POST)."""
    db = dbConnection()
    oid = _objectid(mesa_id)
    mesa = db['mesas'].find_one({'_id': oid}) if oid else None
    if mesa is None:
        abort(404)

    accion = url_for('mesas.editar', mesa_id=mesa_id)

    if request.method == 'POST':
        datos, error = _leer_formulario(db, actual_id=oid)
        if error:
            form = {c: request.form.get(c, '') for c in CAMPOS}
            return _mostrar_formulario('Editar mesa', accion, form, error)
        db['mesas'].update_one({'_id': oid}, {'$set': datos})
        return redirect(url_for('mesas.listar'))

    form = {c: mesa.get(c, '') for c in CAMPOS}
    return _mostrar_formulario('Editar mesa', accion, form)


@mesas_bp.route('/<mesa_id>/eliminar', methods=['GET', 'POST'])
def eliminar(mesa_id):
    """DELETE: GET muestra la confirmación y POST elimina (si la mesa no tiene pedidos)."""
    db = dbConnection()
    oid = _objectid(mesa_id)
    mesa = db['mesas'].find_one({'_id': oid}) if oid else None
    if mesa is None:
        abort(404)

    numero = mesa.get('numero', '')
    bloqueo = None
    if db['pedidos'].find_one({'mesa_id': oid}) is not None:
        bloqueo = 'No se puede eliminar la mesa %s: tiene pedidos registrados.' % numero

    if request.method == 'POST' and bloqueo is None:
        db['mesas'].delete_one({'_id': oid})
        return redirect(url_for('mesas.listar'))

    return render_template('confirmar_eliminar.html', titulo='Eliminar mesa',
                           pregunta='¿Seguro que quieres eliminar la mesa %s?' % numero,
                           detalles=['Capacidad: %s personas' % mesa.get('capacidad', ''),
                                     'Estado: %s' % mesa.get('estado', '')],
                           bloqueo=bloqueo,
                           accion=url_for('mesas.eliminar', mesa_id=mesa_id),
                           volver=url_for('mesas.listar')), (409 if bloqueo and request.method == 'POST' else 200)
