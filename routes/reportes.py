from datetime import date, datetime, time, timedelta

from flask import Blueprint, redirect, render_template, request, url_for

from database import dbConnection
from models.plato import CATEGORIAS
from models.reporte_platos import ID_REPORTE, generar_reporte_platos
from models.reporte_ventas import MAX_DIAS, generar_reportes

reportes_bp = Blueprint('reportes', __name__, url_prefix='/reportes')

DIAS_POR_DEFECTO = 30


# ---------- Funciones auxiliares ----------

def _leer_fecha(texto):
    """Convierte 'AAAA-MM-DD' en date. Devuelve None si no es válida."""
    try:
        return date.fromisoformat((texto or '').strip())
    except ValueError:
        return None


def _leer_rango(desde_txt, hasta_txt):
    """Valida el rango de fechas. Devuelve (desde, hasta, error)."""
    if not desde_txt or not hasta_txt:
        return None, None, 'Elige la fecha de inicio y la fecha final.'
    desde = _leer_fecha(desde_txt)
    hasta = _leer_fecha(hasta_txt)
    if desde is None or hasta is None:
        return None, None, 'Las fechas no son válidas.'
    if desde > hasta:
        return None, None, 'La fecha de inicio no puede ser posterior a la fecha final.'
    if (hasta - desde).days + 1 > MAX_DIAS:
        return None, None, 'El rango no puede pasar de %d días.' % MAX_DIAS
    return desde, hasta, None


def _rango_por_defecto():
    hoy = date.today()
    return hoy - timedelta(days=DIAS_POR_DEFECTO - 1), hoy


def _mostrar(db, desde, hasta, error=None, actualizados=None):
    """Arma la página con los reportes guardados dentro del rango."""
    filtro = {'fecha': {'$gte': datetime.combine(desde, time.min),
                        '$lt': datetime.combine(hasta + timedelta(days=1), time.min)}}
    reportes = list(db['reportes_ventas'].find(filtro).sort('fecha', -1))

    # Hora de la última actualización de cualquier reporte guardado
    ultimo = db['reportes_ventas'].find_one(sort=[('actualizado_en', -1)])
    ultima_actualizacion = ultimo.get('actualizado_en') if ultimo else None

    sin_pedidos = bool(reportes) and all(r.get('cantidad_pedidos', 0) == 0 for r in reportes)

    return render_template('reportes/lista.html', reportes=reportes, categorias=CATEGORIAS,
                           desde=desde.isoformat(), hasta=hasta.isoformat(), error=error,
                           actualizados=actualizados, sin_pedidos=sin_pedidos,
                           ultima_actualizacion=ultima_actualizacion), (400 if error else 200)


def datos_tablero(db):
    """Prepara los datos del tablero de la página de inicio (platos top y horas pico)."""
    doc = db['reportes_platos'].find_one({'_id': ID_REPORTE})
    if doc is None:
        return {'generado_en': None}

    top = doc.get('top_platos', [])
    max_cantidad = max((p.get('cantidad', 0) for p in top), default=0)
    for p in top:
        p['pct'] = round(p.get('cantidad', 0) / max_cantidad * 100) if max_cantidad else 0

    horas = doc.get('ventas_por_hora', [])
    max_pedidos = max((h.get('pedidos', 0) for h in horas), default=0)
    for h in horas:
        h['pct'] = round(h.get('pedidos', 0) / max_pedidos * 100) if max_pedidos else 0
        h['pico'] = max_pedidos > 0 and h.get('pedidos', 0) == max_pedidos
    horas_pico = ['%02d:00' % h['hora'] for h in horas if h['pico']]

    return {'generado_en': doc.get('generado_en'), 'top_platos': top, 'horas': horas,
            'horas_pico': horas_pico, 'max_pedidos': max_pedidos}


# ---------- Rutas ----------

# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@reportes_bp.route('/')
def listar():
    """READ: reportes diarios guardados. Filtro: ?desde=AAAA-MM-DD&hasta=AAAA-MM-DD."""
    db = dbConnection()
    desde_txt = request.args.get('desde', '').strip()
    hasta_txt = request.args.get('hasta', '').strip()

    if not desde_txt and not hasta_txt:
        desde, hasta = _rango_por_defecto()
        return _mostrar(db, desde, hasta)

    desde, hasta, error = _leer_rango(desde_txt, hasta_txt)
    if error:
        desde, hasta = _rango_por_defecto()
        return _mostrar(db, desde, hasta, error)

    actualizados = request.args.get('actualizados', '')
    return _mostrar(db, desde, hasta, actualizados=int(actualizados) if actualizados.isdecimal() else None)


@reportes_bp.route('/actualizar', methods=['POST'])
def actualizar():
    """CREATE/UPDATE: calcula el reporte de cada día del rango y lo guarda (upsert por fecha)."""
    db = dbConnection()
    desde, hasta, error = _leer_rango(request.form.get('desde', '').strip(),
                                      request.form.get('hasta', '').strip())
    if error:
        desde_defecto, hasta_defecto = _rango_por_defecto()
        return _mostrar(db, _leer_fecha(request.form.get('desde')) or desde_defecto,
                        _leer_fecha(request.form.get('hasta')) or hasta_defecto, error)

    dias = generar_reportes(db, desde, hasta)
    return redirect(url_for('reportes.listar', desde=desde.isoformat(),
                            hasta=hasta.isoformat(), actualizados=dias))


@reportes_bp.route('/platos/actualizar', methods=['POST'])
def actualizar_platos():
    """Recalcula el top de platos y las ventas por hora, y vuelve al tablero del inicio."""
    generar_reporte_platos(dbConnection())
    return redirect(url_for('home'))
