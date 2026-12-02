"""Funciones de apoyo para las búsquedas."""
import math
import unicodedata


def normalizar(texto):
    """Pasa a minúsculas y quita las tildes, para comparar textos ('Maní' == 'mani')."""
    texto = unicodedata.normalize('NFD', str(texto).lower())
    return ''.join(c for c in texto if unicodedata.category(c) != 'Mn')


def leer_numero(texto):
    """Convierte un texto en número (acepta coma o punto). Devuelve None si no es válido."""
    if not texto:
        return None
    try:
        numero = float(str(texto).strip().replace(',', '.'))
    except ValueError:
        return None
    if not math.isfinite(numero) or numero < 0:
        return None
    return numero


def leer_rango(minimo_txt, maximo_txt, nombre):
    """Interpreta el rango de un formulario de búsqueda.

    Devuelve (minimo, maximo, avisos). Si algún valor no sirve, se ignora y se avisa.
    """
    avisos = []
    minimo = leer_numero(minimo_txt)
    maximo = leer_numero(maximo_txt)
    if minimo_txt and minimo is None:
        avisos.append('El %s mínimo no es un número válido.' % nombre)
    if maximo_txt and maximo is None:
        avisos.append('El %s máximo no es un número válido.' % nombre)
    if minimo is not None and maximo is not None and minimo > maximo:
        avisos.append('El %s mínimo no puede ser mayor que el máximo.' % nombre)
        minimo = maximo = None
    return minimo, maximo, avisos


def en_rango(valor, minimo, maximo):
    """True si el valor está dentro del rango. Un límite None no se aplica."""
    if minimo is None and maximo is None:
        return True
    try:
        valor = float(valor)
    except (TypeError, ValueError):
        return False
    if minimo is not None and valor < minimo:
        return False
    if maximo is not None and valor > maximo:
        return False
    return True
