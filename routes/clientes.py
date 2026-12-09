import re

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.cliente import Cliente

clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')

CAMPOS = ('nombre', 'telefono', 'email')
PATRON_EMAIL = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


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
    nombre = request.form.get('nombre', '').strip()
    telefono = request.form.get('telefono', '').strip()
    email = request.form.get('email', '').strip().lower()

    if not nombre or not telefono or not email:
        return None, 'Completa todos los campos.'

    solo_validos = all(c.isdigit() or c in ' +-' for c in telefono)
    if not solo_validos or sum(c.isdigit() for c in telefono) < 6:
        return None, 'El teléfono no es válido (solo números, espacios, + y -).'

    if not PATRON_EMAIL.match(email):
        return None, 'El email no es válido.'

    repetido = db['clientes'].find_one({'email': email})
    if repetido is not None and repetido['_id'] != actual_id:
        return None, 'Ya existe un cliente con ese email.'

    return Cliente(nombre, telefono, email).toDBCollection(), None


def _mostrar_lista(db, error=None):
    clientes = list(db['clientes'].find().sort('nombre', 1))
    return render_template('clientes/lista.html', clientes=clientes, error=error), (409 if error else 200)


def _mostrar_formulario(titulo, accion, form, error=None):
    return render_template('clientes/formulario.html', titulo=titulo, accion=accion,
                           form=form, error=error), (400 if error else 200)


# ---------- Rutas del CRUD ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@clientes_bp.route('/')
def listar():
    """READ: lista de clientes."""
    return _mostrar_lista(dbConnection())


@clientes_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda el cliente (POST)."""
    db = dbConnection()
    accion = url_for('clientes.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario(db)
        if error:
            form = {c: request.form.get(c, '') for c in CAMPOS}
            return _mostrar_formulario('Nuevo cliente', accion, form, error)
        db['clientes'].insert_one(datos)
        return redirect(url_for('clientes.listar'))

    return _mostrar_formulario('Nuevo cliente', accion, {c: '' for c in CAMPOS})


@clientes_bp.route('/<cliente_id>/editar', methods=['GET', 'POST'])
def editar(cliente_id):
    """UPDATE: muestra el formulario con los datos (GET) y los actualiza (POST)."""
    db = dbConnection()
    oid = _objectid(cliente_id)
    cliente = db['clientes'].find_one({'_id': oid}) if oid else None
    if cliente is None:
        abort(404)

    accion = url_for('clientes.editar', cliente_id=cliente_id)

    if request.method == 'POST':
        datos, error = _leer_formulario(db, actual_id=oid)
        if error:
            form = {c: request.form.get(c, '') for c in CAMPOS}
            return _mostrar_formulario('Editar cliente', accion, form, error)
        db['clientes'].update_one({'_id': oid}, {'$set': datos})
        return redirect(url_for('clientes.listar'))

    form = {c: cliente.get(c, '') for c in CAMPOS}
    return _mostrar_formulario('Editar cliente', accion, form)


@clientes_bp.route('/<cliente_id>/eliminar', methods=['POST'])
def eliminar(cliente_id):
    """DELETE: elimina el cliente (si no tiene pedidos)."""
    db = dbConnection()
    oid = _objectid(cliente_id)
    cliente = db['clientes'].find_one({'_id': oid}) if oid else None
    if cliente is None:
        abort(404)

    if db['pedidos'].find_one({'cliente_id': oid}) is not None:
        return _mostrar_lista(db, 'No se puede eliminar a "%s": tiene pedidos registrados.'
                              % cliente.get('nombre', ''))

    db['clientes'].delete_one({'_id': oid})
    db['resenas'].delete_many({'cliente_id': oid})
    return redirect(url_for('clientes.listar'))
