from flask import Blueprint, render_template

mesas_bp = Blueprint('mesas', __name__, url_prefix='/mesas')


# IMPORTANTE: mantener el nombre de la función 'listar', el navbar de base.html la usa
@mesas_bp.route('/')
def listar():
    # TODO (Benjamin): CRUD completo de Mesa (crear, listar, editar, eliminar)
    # Usa models/mesa.py y crea tus plantillas en templates/mesas/
    return render_template('en_construccion.html', entidad='Mesas')
