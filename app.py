from flask import Flask, render_template

from routes.clientes import clientes_bp
from routes.mesas import mesas_bp
from routes.platos import platos_bp
from routes.pedidos import pedidos_bp
from routes.carritos import carritos_bp

app = Flask(__name__)

# Cada entidad tiene su propio Blueprint en routes/
app.register_blueprint(clientes_bp)
app.register_blueprint(mesas_bp)
app.register_blueprint(platos_bp)
app.register_blueprint(pedidos_bp)
app.register_blueprint(carritos_bp)

@app.route('/')
def home():
    return render_template('index.html')


@app.errorhandler(404)
def notFound(error=None):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True, port=4000)
