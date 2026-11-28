from flask import Blueprint, render_template

pedidos_bp = Blueprint('pedidos', __name__, url_prefix='/pedidos')


# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@pedidos_bp.route('/')
def listar():
    # TODO (Andres): CRUD completo de Pedido (crear, listar, editar, eliminar)
    # Usa models/pedido.py y crea tus plantillas en templates/pedidos/
    return render_template('en_construccion.html', entidad='Pedidos')
