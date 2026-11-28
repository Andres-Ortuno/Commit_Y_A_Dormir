from flask import Blueprint, render_template

platos_bp = Blueprint('platos', __name__, url_prefix='/platos')


# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@platos_bp.route('/')
def listar():
    # TODO (Sebastian): CRUD completo de Plato (crear, listar, editar, eliminar)
    # Usa models/plato.py y crea tus plantillas en templates/platos/
    return render_template('en_construccion.html', entidad='Platos')
