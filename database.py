"""
Conexión única a MongoDB para todo el proyecto.

Uso desde cualquier módulo:
    from database import dbConnection
    db = dbConnection()
    db["platos"].find()
"""
import os

import certifi
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConfigurationError, ConnectionFailure

# Lee las variables del archivo .env (que NO se sube al repo)
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME", "restaurante_db")

# Se guardan a nivel de módulo para reutilizar la misma conexión
_client = None
_db = None


def dbConnection():
    """Devuelve la base de datos. Crea la conexión solo la primera vez."""
    global _client, _db

    if _db is not None:
        return _db

    if not MONGO_URI:
        raise RuntimeError("Falta la variable MONGO_URI en el archivo .env")

    try:
        _client = MongoClient(
            MONGO_URI,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=5000,
        )
        # MongoClient no conecta de verdad hasta usarse; el ping lo comprueba
        _client.admin.command("ping")
        db = _client[DB_NAME]
        # Una sola reseña por cliente y plato (índice único compuesto)
        db["resenas"].create_index([("plato_id", 1), ("cliente_id", 1)], unique=True)
        _db = db
    except (ConnectionFailure, ConfigurationError) as e:
        raise RuntimeError(f"Error de conexión con la base de datos: {e}") from e

    return _db
