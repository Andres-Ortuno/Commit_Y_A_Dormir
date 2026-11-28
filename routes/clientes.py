from flask import Blueprint, render_template

clientes_bp = Blueprint('clientes', __name__, url_prefix='/clientes')


# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@clientes_bp.route('/')
def listar():
    # TODO (Gonzalo): CRUD completo de Cliente (crear, listar, editar, eliminar)
    # Usa models/cliente.py y crea tus plantillas en templates/clientes/
    return render_template('en_construccion.html', entidad='Clientes')
