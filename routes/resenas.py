from bson.errors import InvalidId
from bson.objectid import ObjectId
from flask import Blueprint, abort, redirect, render_template, request, url_for
from pymongo.errors import DuplicateKeyError

from database import dbConnection
from models.resena import (MAX_AUTOR, MAX_COMENTARIO, MAX_ESTRELLAS, MAX_RESPUESTA,
                           MIN_ESTRELLAS, Resena, Respuesta)

# Las reseñas siempre pertenecen a un plato: /platos/<plato_id>/resenas/
resenas_bp = Blueprint('resenas', __name__, url_prefix='/platos/<plato_id>/resenas')

REPETIDA = 'Ese cliente ya reseñó este plato. Puede editar su reseña en la lista.'


# ---------- Funciones auxiliares ----------

def _objectid(valor):
    """Convierte un texto en ObjectId. Devuelve None si no es válido."""
    if not valor:
        return None
    try:
        return ObjectId(valor)
    except (InvalidId, TypeError):
        return None


def _buscar(db, coleccion, valor, **filtro):
    """Devuelve el documento con ese id, o responde 404."""
    oid = _objectid(valor)
    documento = db[coleccion].find_one({'_id': oid, **filtro}) if oid else None
    if documento is None:
        abort(404)
    return documento


def _leer_opinion():
    """Valida estrellas y comentario. Devuelve (datos, error); uno de los dos es None."""
    estrellas_txt = request.form.get('estrellas', '').strip()
    # El navegador envía los saltos de línea como \r\n; cuentan como un solo carácter
    comentario = request.form.get('comentario', '').replace('\r\n', '\n').strip()

    validas = [str(n) for n in range(MIN_ESTRELLAS, MAX_ESTRELLAS + 1)]
    if estrellas_txt not in validas:
        return None, 'Elige entre %d y %d estrellas.' % (MIN_ESTRELLAS, MAX_ESTRELLAS)
    if len(comentario) > MAX_COMENTARIO:
        return None, 'El comentario no puede pasar de %d caracteres.' % MAX_COMENTARIO

    return {'estrellas': int(estrellas_txt), 'comentario': comentario}, None


def _form_desde_request():
    return {c: request.form.get(c, '') for c in ('cliente_id', 'estrellas', 'comentario')}


def _buscar_respuesta(respuestas, valor):
    """Devuelve la respuesta con ese id dentro de la lista, o responde 404."""
    oid = _objectid(valor)
    for respuesta in respuestas:
        if respuesta['_id'] == oid:
            return respuesta
    abort(404)


def _leer_respuesta():
    """Valida autor y texto. Devuelve (datos, error); uno de los dos es None."""
    autor = request.form.get('autor', '').strip()
    texto = request.form.get('texto', '').replace('\r\n', '\n').strip()

    if not autor or not texto:
        return None, 'Escribe tu nombre y la respuesta.'
    if len(autor) > MAX_AUTOR:
        return None, 'El nombre no puede pasar de %d caracteres.' % MAX_AUTOR
    if len(texto) > MAX_RESPUESTA:
        return None, 'La respuesta no puede pasar de %d caracteres.' % MAX_RESPUESTA

    return Respuesta(autor, texto).toDocument(), None


def _mostrar_lista(db, plato, form=None, error=None, codigo=200, borrador=None):
    clientes = list(db['clientes'].find().sort('nombre', 1))
    nombres = {c['_id']: c.get('nombre', '?') for c in clientes}
    resenas = list(db['resenas'].find({'plato_id': plato['_id']}).sort('fecha', -1))
    promedio = sum(r['estrellas'] for r in resenas) / len(resenas) if resenas else None

    return render_template(
        'resenas/lista.html',
        plato=plato,
        clientes=clientes,
        nombres=nombres,
        resenas=resenas,
        promedio=promedio,
        form=form or {'cliente_id': '', 'estrellas': '', 'comentario': ''},
        error=error,
        max_estrellas=MAX_ESTRELLAS,
        max_comentario=MAX_COMENTARIO,
        max_respuesta=MAX_RESPUESTA,
        max_autor=MAX_AUTOR,
        # Respuesta que no pasó la validación: se vuelve a mostrar en su formulario
        borrador=borrador or {'destino': '', 'autor': '', 'texto': ''}
    ), codigo


def _mostrar_formulario(plato, resena, autor, form, error=None):
    return render_template(
        'resenas/formulario.html',
        plato=plato,
        resena=resena,
        autor=autor,
        form=form,
        error=error,
        max_estrellas=MAX_ESTRELLAS,
        max_comentario=MAX_COMENTARIO
    ), (400 if error else 200)


def _confirmar(plato_id, titulo, pregunta, detalles):
    """Página .../eliminar compartida por todo el proyecto. El POST va a la misma URL."""
    return render_template('confirmar_eliminar.html', titulo=titulo, pregunta=pregunta,
                           detalles=detalles, bloqueo=None, accion=request.path,
                           volver=url_for('resenas.listar', plato_id=plato_id))


# ---------- Rutas del CRUD ----------

@resenas_bp.route('/', methods=['GET', 'POST'])
def listar(plato_id):
    """Muestra las reseñas del plato (GET) y guarda una nueva (POST)."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)

    if request.method != 'POST':
        return _mostrar_lista(db, plato)

    cliente_id = _objectid(request.form.get('cliente_id'))
    if cliente_id is None or db['clientes'].find_one({'_id': cliente_id}) is None:
        return _mostrar_lista(db, plato, _form_desde_request(), 'Elige un cliente de la lista.', 400)

    opinion, error = _leer_opinion()
    if error:
        return _mostrar_lista(db, plato, _form_desde_request(), error, 400)

    try:
        # El índice único (plato_id, cliente_id) impide la segunda reseña
        db['resenas'].insert_one(Resena(plato['_id'], cliente_id, **opinion).toDBCollection())
    except DuplicateKeyError:
        return _mostrar_lista(db, plato, _form_desde_request(), REPETIDA, 409)

    return redirect(url_for('resenas.listar', plato_id=plato_id))


@resenas_bp.route('/<resena_id>/editar', methods=['GET', 'POST'])
def editar(plato_id, resena_id):
    """Cambia las estrellas y el comentario. El autor y la fecha no cambian."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)
    resena = _buscar(db, 'resenas', resena_id, plato_id=plato['_id'])
    cliente = db['clientes'].find_one({'_id': resena['cliente_id']})
    autor = cliente.get('nombre', '?') if cliente else '(cliente eliminado)'

    if request.method == 'POST':
        opinion, error = _leer_opinion()
        if error:
            return _mostrar_formulario(plato, resena, autor, _form_desde_request(), error)
        db['resenas'].update_one({'_id': resena['_id']}, {'$set': opinion})
        return redirect(url_for('resenas.listar', plato_id=plato_id))

    form = {'estrellas': str(resena['estrellas']), 'comentario': resena.get('comentario', '')}
    return _mostrar_formulario(plato, resena, autor, form)


@resenas_bp.route('/<resena_id>/eliminar', methods=['GET', 'POST'])
def eliminar(plato_id, resena_id):
    """DELETE: GET muestra la confirmación y POST elimina la reseña con su hilo."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)
    resena = _buscar(db, 'resenas', resena_id, plato_id=plato['_id'])

    if request.method == 'POST':
        db['resenas'].delete_one({'_id': resena['_id']})
        return redirect(url_for('resenas.listar', plato_id=plato_id))

    return _confirmar(plato_id, 'Eliminar reseña',
                      '¿Seguro que quieres eliminar esta reseña de "%s"?' % plato.get('nombre', ''),
                      ['Estrellas: %d' % resena['estrellas'],
                       'Comentario: %s' % (resena.get('comentario') or '(sin comentario)')])


# ---------- Hilo de respuestas (2 niveles) ----------

def _responder(plato_id, resena_id, respuesta_id=None):
    """Agrega con $push una respuesta a la reseña, o a una respuesta de primer nivel."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)
    resena = _buscar(db, 'resenas', resena_id, plato_id=plato['_id'])
    filtro, campo = {'_id': resena['_id']}, 'respuestas'

    if respuesta_id is not None:
        padre = _buscar_respuesta(resena.get('respuestas', []), respuesta_id)
        filtro['respuestas._id'] = padre['_id']
        campo = 'respuestas.$.respuestas'

    datos, error = _leer_respuesta()
    if error:
        borrador = {'destino': respuesta_id or resena_id,
                    'autor': request.form.get('autor', ''),
                    'texto': request.form.get('texto', '')}
        return _mostrar_lista(db, plato, error=error, codigo=400, borrador=borrador)

    db['resenas'].update_one(filtro, {'$push': {campo: datos}})
    return redirect(url_for('resenas.listar', plato_id=plato_id))


@resenas_bp.route('/<resena_id>/respuestas', methods=['POST'])
def responder(plato_id, resena_id):
    """Primer nivel: respuesta a una reseña."""
    return _responder(plato_id, resena_id)


@resenas_bp.route('/<resena_id>/respuestas/<respuesta_id>/respuestas', methods=['POST'])
def responder_respuesta(plato_id, resena_id, respuesta_id):
    """Segundo nivel: respuesta a una respuesta. No hay un tercer nivel."""
    return _responder(plato_id, resena_id, respuesta_id)


@resenas_bp.route('/<resena_id>/respuestas/<respuesta_id>/eliminar', methods=['GET', 'POST'])
def eliminar_respuesta(plato_id, resena_id, respuesta_id):
    """GET confirma; POST quita con $pull la respuesta de primer nivel y sus sub-respuestas."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)
    resena = _buscar(db, 'resenas', resena_id, plato_id=plato['_id'])
    respuesta = _buscar_respuesta(resena.get('respuestas', []), respuesta_id)

    if request.method != 'POST':
        return _confirmar(plato_id, 'Eliminar respuesta',
                          '¿Seguro que quieres eliminar esta respuesta y las que tiene debajo?',
                          ['Autor: %s' % respuesta['autor'], 'Respuesta: %s' % respuesta['texto']])

    db['resenas'].update_one({'_id': resena['_id']},
                             {'$pull': {'respuestas': {'_id': respuesta['_id']}}})
    return redirect(url_for('resenas.listar', plato_id=plato_id))


@resenas_bp.route('/<resena_id>/respuestas/<respuesta_id>/respuestas/<sub_id>/eliminar',
                  methods=['GET', 'POST'])
def eliminar_subrespuesta(plato_id, resena_id, respuesta_id, sub_id):
    """GET confirma; POST quita con $pull una respuesta de segundo nivel."""
    db = dbConnection()
    plato = _buscar(db, 'platos', plato_id)
    resena = _buscar(db, 'resenas', resena_id, plato_id=plato['_id'])
    padre = _buscar_respuesta(resena.get('respuestas', []), respuesta_id)
    sub = _buscar_respuesta(padre.get('respuestas', []), sub_id)

    if request.method != 'POST':
        return _confirmar(plato_id, 'Eliminar respuesta',
                          '¿Seguro que quieres eliminar esta respuesta?',
                          ['Autor: %s' % sub['autor'], 'Respuesta: %s' % sub['texto']])

    db['resenas'].update_one({'_id': resena['_id'], 'respuestas._id': padre['_id']},
                             {'$pull': {'respuestas.$.respuestas': {'_id': sub['_id']}}})
    return redirect(url_for('resenas.listar', plato_id=plato_id))
