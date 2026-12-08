from datetime import datetime

from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, jsonify, redirect, render_template, request, url_for
from pymongo.errors import DuplicateKeyError

from database import dbConnection
from models.carrito import Carrito, asegurar_indices, calcular_total
from models.pedido import Pedido

carritos_bp = Blueprint('carritos', __name__, url_prefix='/carritos')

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


def _leer_cantidad(por_defecto=None):
    """Lee 'cantidad' del formulario o del JSON. Devuelve None si no es un entero de 1 a 99."""
    datos = request.get_json(silent=True) if request.is_json else None
    valor = (datos or {}).get('cantidad') if datos is not None else request.form.get('cantidad')
    if valor is None or str(valor).strip() == '':
        valor = por_defecto
    texto = str(valor).strip() if valor is not None else ''
    if not texto.isdecimal() or not 1 <= int(texto) <= MAX_CANTIDAD:
        return None
    return int(texto)


def _leer_plato_id():
    datos = request.get_json(silent=True) if request.is_json else None
    valor = (datos or {}).get('plato_id') if datos is not None else request.form.get('plato_id')
    return _objectid(valor)


def _cliente_o_404(db, cliente_id):
    asegurar_indices(db)
    oid = _objectid(cliente_id)
    if oid is None or db['clientes'].find_one({'_id': oid}) is None:
        abort(404)
    return oid


def _carrito_activo(db, cliente_oid):
    """Devuelve el carrito activo del cliente, o None si todavía no tiene."""
    return db['carritos'].find_one({'cliente_id': cliente_oid, 'estado': 'activo'})


def _guardar(db, cliente_oid, carrito, items):
    """Guarda los items, recalcula el total y actualiza la fecha. Crea el carrito si no existe."""
    if carrito is None:
        doc = Carrito(cliente_oid, items).toDBCollection()
        doc['_id'] = db['carritos'].insert_one(doc).inserted_id
        return doc
    cambios = {'items': items, 'total': calcular_total(items),
               'fecha_actualizacion': datetime.now()}
    db['carritos'].update_one({'_id': carrito['_id']}, {'$set': cambios})
    carrito.update(cambios)
    return carrito


def _vista(cliente_oid, carrito):
    """Carrito en formato JSON. Si el cliente aún no tiene, devuelve uno vacío (sin guardarlo)."""
    if carrito is None:
        carrito = Carrito(cliente_oid).toDBCollection()
        carrito['fecha_actualizacion'] = None
    return {
        'cliente_id': str(cliente_oid),
        'items': [{'plato_id': str(i['plato_id']), 'nombre': i['nombre'],
                   'precio': i['precio'], 'cantidad': i['cantidad']}
                  for i in carrito['items']],
        'total': carrito['total'],
        'estado': carrito['estado'],
        'fecha_actualizacion': (carrito['fecha_actualizacion'].isoformat()
                                if carrito['fecha_actualizacion'] else None)
    }


def _error(mensaje, codigo=400):
    return jsonify({'error': mensaje}), codigo


# ---------- Rutas ----------

@carritos_bp.route('/<cliente_id>')
def ver(cliente_id):
    """READ: carrito activo del cliente (vacío si todavía no agregó nada)."""
    db = dbConnection()
    cliente_oid = _cliente_o_404(db, cliente_id)
    return jsonify(_vista(cliente_oid, _carrito_activo(db, cliente_oid)))


@carritos_bp.route('/<cliente_id>/items', methods=['POST'])
def agregar(cliente_id):
    """Agrega un plato (plato_id, cantidad; por defecto 1). Si ya estaba, suma la cantidad."""
    db = dbConnection()
    cliente_oid = _cliente_o_404(db, cliente_id)

    plato_oid = _leer_plato_id()
    plato = db['platos'].find_one({'_id': plato_oid}) if plato_oid else None
    if plato is None:
        return _error('Elige un plato de la lista.')
    if not plato.get('disponible', True):
        return _error('El plato "%s" no está disponible.' % plato.get('nombre', ''))
    cantidad = _leer_cantidad(por_defecto=1)
    if cantidad is None:
        return _error('La cantidad debe ser un número entero entre 1 y %d.' % MAX_CANTIDAD)
    try:
        # Nombre y precio se toman de la base de datos, nunca del formulario
        precio = float(plato['precio'])
    except (KeyError, TypeError, ValueError):
        return _error('El plato "%s" no tiene un precio válido.' % plato.get('nombre', ''))

    carrito = _carrito_activo(db, cliente_oid)
    items = list(carrito['items']) if carrito else []
    for item in items:
        if item['plato_id'] == plato_oid:
            if item['cantidad'] + cantidad > MAX_CANTIDAD:
                return _error('No puedes tener más de %d unidades de un mismo plato.' % MAX_CANTIDAD)
            item['cantidad'] += cantidad   # nombre y precio se conservan: son los del momento
            break
    else:
        items.append({'plato_id': plato_oid, 'nombre': plato.get('nombre', ''),
                      'precio': precio, 'cantidad': cantidad})

    try:
        carrito = _guardar(db, cliente_oid, carrito, items)
    except DuplicateKeyError:
        # Otra petición creó el carrito justo antes (índice único): hay que intentar de nuevo
        return _error('El carrito se estaba creando en otra petición. Intenta de nuevo.', 409)
    return jsonify(_vista(cliente_oid, carrito)), 201


@carritos_bp.route('/<cliente_id>/items/<plato_id>/cantidad', methods=['POST'])
def cambiar_cantidad(cliente_id, plato_id):
    """Cambia la cantidad de un plato que ya está en el carrito (1 a 99)."""
    db = dbConnection()
    cliente_oid = _cliente_o_404(db, cliente_id)
    plato_oid = _objectid(plato_id)
    carrito = _carrito_activo(db, cliente_oid)
    items = list(carrito['items']) if carrito else []
    item = next((i for i in items if i['plato_id'] == plato_oid), None)
    if item is None:
        abort(404)

    cantidad = _leer_cantidad()
    if cantidad is None:
        return _error('La cantidad debe ser un número entero entre 1 y %d. '
                      'Para sacar el plato usa "quitar".' % MAX_CANTIDAD)
    item['cantidad'] = cantidad

    carrito = _guardar(db, cliente_oid, carrito, items)
    return jsonify(_vista(cliente_oid, carrito))


@carritos_bp.route('/<cliente_id>/items/<plato_id>/quitar', methods=['POST'])
def quitar(cliente_id, plato_id):
    """Quita un plato del carrito."""
    db = dbConnection()
    cliente_oid = _cliente_o_404(db, cliente_id)
    plato_oid = _objectid(plato_id)
    carrito = _carrito_activo(db, cliente_oid)
    items = list(carrito['items']) if carrito else []
    restantes = [i for i in items if i['plato_id'] != plato_oid]
    if len(restantes) == len(items):
        abort(404)

    carrito = _guardar(db, cliente_oid, carrito, restantes)
    return jsonify(_vista(cliente_oid, carrito))


# ---------- Confirmar el carrito como pedido (páginas HTML) ----------

def _mostrar_confirmacion(db, cliente, carrito, mesa_id='', error=None, avisos=None, codigo=200):
    items = [{'nombre': i['nombre'], 'precio': i['precio'], 'cantidad': i['cantidad'],
              'subtotal': round(i['cantidad'] * i['precio'], 2)}
             for i in (carrito['items'] if carrito else [])]
    return render_template(
        'carritos/confirmar.html',
        cliente=cliente,
        items=items,
        total=carrito['total'] if carrito else 0,
        mesas=list(db['mesas'].find().sort('numero', 1)),
        mesa_id=str(mesa_id or ''),
        error=error,
        avisos=avisos or [],
        accion=url_for('carritos.confirmar', cliente_id=str(cliente['_id']))
    ), codigo


def _revalidar(db, items):
    """Compara cada ítem con el menú actual.

    Devuelve (items_vigentes, avisos): quita los platos que ya no existen o no
    están disponibles, y actualiza el precio de los que cambiaron.
    """
    vigentes, avisos = [], []
    for item in items:
        plato = db['platos'].find_one({'_id': item['plato_id']})
        if plato is None or not plato.get('disponible', True):
            avisos.append('El plato "%s" ya no está disponible y se quitó del carrito.' % item['nombre'])
            continue
        try:
            precio = float(plato['precio'])
        except (KeyError, TypeError, ValueError):
            avisos.append('El plato "%s" no tiene un precio válido y se quitó del carrito.' % item['nombre'])
            continue
        if abs(precio - item['precio']) > 0.005:
            avisos.append('El precio de "%s" cambió de %.2f a %.2f.' % (item['nombre'], item['precio'], precio))
            item = dict(item, precio=precio)
        vigentes.append(item)
    return vigentes, avisos


@carritos_bp.route('/<cliente_id>/confirmar', methods=['GET', 'POST'])
def confirmar(cliente_id):
    """GET muestra el carrito con el botón "Confirmar" (pide la mesa). POST crea el pedido."""
    db = dbConnection()
    cliente_oid = _cliente_o_404(db, cliente_id)
    cliente = db['clientes'].find_one({'_id': cliente_oid})
    carrito = _carrito_activo(db, cliente_oid)

    if request.method == 'GET':
        return _mostrar_confirmacion(db, cliente, carrito)

    mesa_txt = request.form.get('mesa_id', '')
    if carrito is None or not carrito['items']:
        return _mostrar_confirmacion(db, cliente, carrito, mesa_txt,
                                     'El carrito está vacío. Agrega platos antes de confirmar.', codigo=400)
    mesa_oid = _objectid(mesa_txt)
    if mesa_oid is None or db['mesas'].find_one({'_id': mesa_oid}) is None:
        return _mostrar_confirmacion(db, cliente, carrito, mesa_txt, 'Elige una mesa de la lista.', codigo=400)

    # Revalida disponibilidad y precios. Si algo cambió, se actualiza el carrito y
    # NO se crea el pedido: la persona debe ver el total nuevo y confirmar otra vez.
    items, avisos = _revalidar(db, carrito['items'])
    if avisos:
        carrito = _guardar(db, cliente_oid, carrito, items)
        return _mostrar_confirmacion(db, cliente, carrito, mesa_txt,
                                     'Revisa los cambios y confirma de nuevo.', avisos, 409)

    # El carrito pasa a 'confirmado' primero (no se borra). Si dos clics llegan a la vez,
    # solo uno logra el cambio y el otro no crea un pedido repetido.
    ahora = datetime.now()
    reclamo = db['carritos'].update_one({'_id': carrito['_id'], 'estado': 'activo'},
                                        {'$set': {'estado': 'confirmado', 'fecha_actualizacion': ahora}})
    if reclamo.modified_count != 1:
        return _mostrar_confirmacion(db, cliente, None, mesa_txt,
                                     'Este carrito ya fue confirmado.', codigo=409)
    try:
        pedido_items = [{'plato_id': i['plato_id'], 'cantidad': i['cantidad'],
                         'precio_unitario': i['precio']} for i in items]
        pedido = Pedido(cliente_oid, mesa_oid, pedido_items).toDBCollection()
        pedido_id = db['pedidos'].insert_one(pedido).inserted_id
    except Exception:
        # Si no se pudo crear el pedido, el carrito vuelve a estar activo
        db['carritos'].update_one({'_id': carrito['_id']}, {'$set': {'estado': 'activo'}})
        raise
    db['carritos'].update_one({'_id': carrito['_id']}, {'$set': {'pedido_id': pedido_id}})
    return redirect(url_for('pedidos.detalle', pedido_id=str(pedido_id)))
