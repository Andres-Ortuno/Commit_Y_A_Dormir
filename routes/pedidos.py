from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.pedido import ESTADOS, Pedido

pedidos_bp = Blueprint('pedidos', __name__, url_prefix='/pedidos')

MAX_CANTIDAD = 99


# ---------- Funciones auxiliares ----------

def _objectid(valor):
    """Convierte un texto en ObjectId. Devuelve None si no es válido."""
    if not valor:
        return None
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


def _leer_formulario(db, ya_en_pedido=()):
    """Lee y valida el formulario. Devuelve (datos, error); uno de los dos es None.

    ya_en_pedido: ids de platos que el pedido ya tenía. Al editar se permiten
    aunque ahora figuren como no disponibles.
    """
    cliente_id = _objectid(request.form.get('cliente_id'))
    if cliente_id is None or db['clientes'].find_one({'_id': cliente_id}) is None:
        return None, 'Elige un cliente de la lista.'

    mesa_id = _objectid(request.form.get('mesa_id'))
    if mesa_id is None or db['mesas'].find_one({'_id': mesa_id}) is None:
        return None, 'Elige una mesa de la lista.'

    estado = request.form.get('estado', 'pendiente')
    if estado not in ESTADOS:
        return None, 'Elige un estado de la lista.'

    items = []
    for plato in db['platos'].find():
        texto = request.form.get('cantidad_' + str(plato['_id']), '').strip()
        if texto == '':
            continue
        if not texto.isdecimal():
            return None, 'Las cantidades deben ser números enteros entre 1 y %d.' % MAX_CANTIDAD
        cantidad = int(texto)
        if cantidad == 0:
            continue
        if cantidad > MAX_CANTIDAD:
            return None, 'Las cantidades deben ser números enteros entre 1 y %d.' % MAX_CANTIDAD
        if not plato.get('disponible', True) and plato['_id'] not in ya_en_pedido:
            return None, 'El plato "%s" no está disponible.' % plato.get('nombre', '')
        try:
            # El precio se toma de la base de datos, nunca del formulario
            precio = float(plato['precio'])
        except (KeyError, TypeError, ValueError):
            return None, 'El plato "%s" no tiene un precio válido.' % plato.get('nombre', '')
        items.append({'plato_id': plato['_id'], 'cantidad': cantidad, 'precio_unitario': precio})

    if not items:
        return None, 'Agrega al menos un plato al pedido.'

    return Pedido(cliente_id, mesa_id, items, estado).toDBCollection(), None


def _form_vacio():
    return {'cliente_id': '', 'mesa_id': '', 'estado': 'pendiente', 'cantidades': {}}


def _form_desde_request():
    """Conserva lo que escribió la persona cuando hay un error."""
    return {
        'cliente_id': request.form.get('cliente_id', ''),
        'mesa_id': request.form.get('mesa_id', ''),
        'estado': request.form.get('estado', 'pendiente'),
        'cantidades': {k[len('cantidad_'):]: v for k, v in request.form.items()
                       if k.startswith('cantidad_')}
    }


def _form_desde_pedido(pedido):
    return {
        'cliente_id': str(pedido.get('cliente_id', '')),
        'mesa_id': str(pedido.get('mesa_id', '')),
        'estado': pedido.get('estado', 'pendiente'),
        'cantidades': {str(i.get('plato_id')): str(i.get('cantidad', 0))
                       for i in pedido.get('items', [])}
    }


def _mostrar_formulario(db, titulo, accion, form, error=None):
    return render_template(
        'pedidos/formulario.html',
        titulo=titulo,
        accion=accion,
        form=form,
        error=error,
        clientes=list(db['clientes'].find().sort('nombre', 1)),
        mesas=list(db['mesas'].find().sort('numero', 1)),
        platos=list(db['platos'].find().sort('nombre', 1)),
        estados=ESTADOS
    ), (400 if error else 200)


def _armar_vista(pedido, clientes, mesas, platos):
    """Reemplaza los ids por nombres para mostrar el pedido en la lista."""
    detalle = []
    for item in pedido.get('items', []):
        plato = platos.get(item.get('plato_id'))
        detalle.append({
            'cantidad': item.get('cantidad', 0),
            'nombre': plato.get('nombre', '?') if plato else '(plato eliminado)'
        })
    cliente = clientes.get(pedido.get('cliente_id'))
    mesa = mesas.get(pedido.get('mesa_id'))
    return {
        'id': str(pedido['_id']),
        'cliente': cliente.get('nombre', '?') if cliente else '(cliente eliminado)',
        'mesa': mesa.get('numero', '?') if mesa else '(mesa eliminada)',
        'platos': detalle,
        'total': pedido.get('total') or 0,
        'estado': pedido.get('estado', 'pendiente'),
        'fecha': pedido.get('fecha')
    }


# ---------- Rutas del CRUD ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@pedidos_bp.route('/')
def listar():
    """READ: lista de pedidos (con filtro opcional ?estado=pendiente)."""
    db = dbConnection()
    estado = request.args.get('estado')
    estado = estado if estado in ESTADOS else None
    filtro = {'estado': estado} if estado else {}

    clientes = {c['_id']: c for c in db['clientes'].find()}
    mesas = {m['_id']: m for m in db['mesas'].find()}
    platos = {p['_id']: p for p in db['platos'].find()}
    pedidos = [_armar_vista(p, clientes, mesas, platos)
               for p in db['pedidos'].find(filtro).sort('fecha', -1)]

    return render_template('pedidos/lista.html', pedidos=pedidos,
                           estados=ESTADOS, estado_actual=estado)


@pedidos_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda el pedido (POST)."""
    db = dbConnection()
    accion = url_for('pedidos.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario(db)
        if error:
            return _mostrar_formulario(db, 'Nuevo pedido', accion, _form_desde_request(), error)
        db['pedidos'].insert_one(datos)
        return redirect(url_for('pedidos.listar'))

    return _mostrar_formulario(db, 'Nuevo pedido', accion, _form_vacio())


@pedidos_bp.route('/<pedido_id>/editar', methods=['GET', 'POST'])
def editar(pedido_id):
    """UPDATE: muestra el formulario con los datos (GET) y los actualiza (POST)."""
    db = dbConnection()
    oid = _objectid(pedido_id)
    pedido = db['pedidos'].find_one({'_id': oid}) if oid else None
    if pedido is None:
        abort(404)

    accion = url_for('pedidos.editar', pedido_id=pedido_id)

    if request.method == 'POST':
        ya_en_pedido = {i.get('plato_id') for i in pedido.get('items', [])}
        datos, error = _leer_formulario(db, ya_en_pedido)
        if error:
            return _mostrar_formulario(db, 'Editar pedido', accion, _form_desde_request(), error)
        datos.pop('fecha')  # la fecha original del pedido no cambia
        db['pedidos'].update_one({'_id': oid}, {'$set': datos})
        return redirect(url_for('pedidos.listar'))

    return _mostrar_formulario(db, 'Editar pedido', accion, _form_desde_pedido(pedido))


@pedidos_bp.route('/<pedido_id>/eliminar', methods=['POST'])
def eliminar(pedido_id):
    """DELETE: elimina el pedido (solo por POST, no por un enlace)."""
    oid = _objectid(pedido_id)
    if oid is None:
        abort(404)
    dbConnection()['pedidos'].delete_one({'_id': oid})
    return redirect(url_for('pedidos.listar'))
