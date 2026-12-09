from flask import Flask, render_template
from pymongo.errors import PyMongoError

from database import dbConnection

from database import dbConnection
from models.notificacion import contar_no_leidas
from routes.clientes import clientes_bp
from routes.mesas import mesas_bp
from routes.platos import platos_bp
from routes.notificaciones import notificaciones_bp
from routes.pedidos import pedidos_bp
from routes.reportes import datos_tablero, reportes_bp
from routes.resenas import resenas_bp

app = Flask(__name__)

# Cada entidad tiene su propio Blueprint en routes/
app.register_blueprint(clientes_bp)
app.register_blueprint(mesas_bp)
app.register_blueprint(platos_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(reportes_bp)
app.register_blueprint(notificaciones_bp)
app.register_blueprint(resenas_bp)


@app.context_processor
def contador_notificaciones():
    """Deja 'no_leidas' disponible en todas las plantillas (lo muestra el navbar)."""
    try:
        return {'no_leidas': contar_no_leidas(dbConnection())}
    except Exception:
        # Si la base falla, el contador no debe tumbar la página: se muestra sin número
        return {'no_leidas': 0}


@app.route('/')
def home():
    # El tablero lee 'reportes_platos'. Si la base no responde, el inicio se muestra igual
    try:
        tablero = datos_tablero(dbConnection())
    except (RuntimeError, PyMongoError):
        tablero = None
    return render_template('index.html', tablero=tablero)


@app.errorhandler(404)
def notFound(error=None):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True, port=4000)
