from flask import Flask, render_template
from pymongo.errors import PyMongoError

from database import dbConnection

from routes.clientes import clientes_bp
from routes.mesas import mesas_bp
from routes.platos import platos_bp
from routes.pedidos import pedidos_bp
from routes.reportes import datos_tablero, reportes_bp

app = Flask(__name__)

# Cada entidad tiene su propio Blueprint en routes/
app.register_blueprint(clientes_bp)
app.register_blueprint(mesas_bp)
app.register_blueprint(platos_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(reportes_bp)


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
