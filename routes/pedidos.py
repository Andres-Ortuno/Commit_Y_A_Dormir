from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for

from database import dbConnection
from models.notificacion import ESTADO_CAMBIADO, PEDIDO_CREADO, notificar_pedido
from models.pedido import ESTADOS, Pedido
from utils import en_rango, leer_rango, normalizar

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
    """READ: lista de pedidos. Filtros: ?estado=, ?q= (nombre del cliente) y ?total_min= / ?total_max=."""
    db = dbConnection()
    estado = request.args.get('estado')
    estado = estado if estado in ESTADOS else None
    filtro = {'estado': estado} if estado else {}

    q = request.args.get('q', '').strip()
    minimo, maximo, avisos = leer_rango(request.args.get('total_min', '').strip(),
                                        request.args.get('total_max', '').strip(), 'total')

    clientes = {c['_id']: c for c in db['clientes'].find()}
    mesas = {m['_id']: m for m in db['mesas'].find()}
    platos = {p['_id']: p for p in db['platos'].find()}
    pedidos = [_armar_vista(p, clientes, mesas, platos)
               for p in db['pedidos'].find(filtro).sort('fecha', -1)]

    if q:
        pedidos = [p for p in pedidos if normalizar(q) in normalizar(p['cliente'])]
    pedidos = [p for p in pedidos if en_rango(p['total'], minimo, maximo)]

    filtros = {'q': q,
               'total_min': request.args.get('total_min', '').strip(),
               'total_max': request.args.get('total_max', '').strip()}
    hay_busqueda = bool(q or minimo is not None or maximo is not None)
    return render_template('pedidos/lista.html', pedidos=pedidos, estados=ESTADOS,
                           estado_actual=estado, filtros=filtros, avisos=avisos,
                           hay_busqueda=hay_busqueda)


@pedidos_bp.route('/<pedido_id>')
def detalle(pedido_id):
    """READ: detalle de un pedido (cliente, mesa y cada plato con su subtotal)."""
    db = dbConnection()
    oid = _objectid(pedido_id)
    pedido = db['pedidos'].find_one({'_id': oid}) if oid else None
    if pedido is None:
        abort(404)

    cliente = db['clientes'].find_one({'_id': pedido.get('cliente_id')}) or {}
    mesa = db['mesas'].find_one({'_id': pedido.get('mesa_id')}) or {}

    items = []
    for item in pedido.get('items', []):
        plato = db['platos'].find_one({'_id': item.get('plato_id')}) or {}
        cantidad = item.get('cantidad', 0)
        precio = item.get('precio_unitario', 0)
        items.append({
            'plato_id': str(item.get('plato_id')),
            'nombre': plato.get('nombre', '(plato eliminado)'),
            'categoria': plato.get('categoria', ''),
            'tiene_imagen': bool(plato.get('tiene_imagen')),
            'imagen_v': plato.get('imagen_v', 0),
            'cantidad': cantidad,
            'precio_unitario': precio,
            'subtotal': round(cantidad * precio, 2)
        })

    vista = {
        'id': str(pedido['_id']),
        'fecha': pedido.get('fecha'),
        'estado': pedido.get('estado', 'pendiente'),
        'total': pedido.get('total') or 0,
        'cliente': {'nombre': cliente.get('nombre', '(cliente eliminado)'),
                    'telefono': cliente.get('telefono', ''),
                    'email': cliente.get('email', '')},
        'mesa': {'numero': mesa.get('numero', '(mesa eliminada)'),
                 'capacidad': mesa.get('capacidad', ''),
                 'estado': mesa.get('estado', '')},
        'items': items
    }
    return render_template('pedidos/detalle.html', pedido=vista)


@pedidos_bp.route('/nuevo', methods=['GET', 'POST'])
def nuevo():
    """CREATE: muestra el formulario (GET) y guarda el pedido (POST)."""
    db = dbConnection()
    accion = url_for('pedidos.nuevo')

    if request.method == 'POST':
        datos, error = _leer_formulario(db)
        if error:
            return _mostrar_formulario(db, 'Nuevo pedido', accion, _form_desde_request(), error)
        pedido_id = db['pedidos'].insert_one(datos).inserted_id
        notificar_pedido(db, PEDIDO_CREADO, pedido_id, datos)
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
        estado_anterior = pedido.get('estado')   # se guarda antes de actualizar
        db['pedidos'].update_one({'_id': oid}, {'$set': datos})
        if datos['estado'] != estado_anterior:
            notificar_pedido(db, ESTADO_CAMBIADO, oid, datos, estado_anterior)
        return redirect(url_for('pedidos.listar'))

    return _mostrar_formulario(db, 'Editar pedido', accion, _form_desde_pedido(pedido))


@pedidos_bp.route('/<pedido_id>/eliminar', methods=['GET', 'POST'])
def eliminar(pedido_id):
    """DELETE: GET muestra la confirmación y POST elimina el pedido."""
    db = dbConnection()
    oid = _objectid(pedido_id)
    pedido = db['pedidos'].find_one({'_id': oid}) if oid else None
    if pedido is None:
        abort(404)

    if request.method == 'POST':
        db['pedidos'].delete_one({'_id': oid})
        return redirect(url_for('pedidos.listar'))

    cliente = db['clientes'].find_one({'_id': pedido.get('cliente_id')}) or {}
    mesa = db['mesas'].find_one({'_id': pedido.get('mesa_id')}) or {}
    nombre = cliente.get('nombre', '(cliente eliminado)')
    return render_template('confirmar_eliminar.html', titulo='Eliminar pedido',
                           pregunta='¿Seguro que quieres eliminar el pedido de %s?' % nombre,
                           detalles=['Mesa: %s' % mesa.get('numero', '(mesa eliminada)'),
                                     'Total: %.2f' % (pedido.get('total') or 0),
                                     'Estado: %s' % pedido.get('estado', '')],
                           bloqueo=None,
                           accion=url_for('pedidos.eliminar', pedido_id=pedido_id),
                           volver=url_for('pedidos.listar'))
