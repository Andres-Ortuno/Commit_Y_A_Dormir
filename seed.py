"""
Carga datos de ejemplo en las 4 colecciones del restaurante.
Ejecutar con:  python seed.py
Se puede correr varias veces: borra los datos anteriores antes de insertar.
"""
from datetime import datetime

from database import dbConnection


def seed():
    db = dbConnection()

    # Limpiar colecciones (las reseñas apuntan a platos y clientes que se borran)
    for nombre in ["platos", "mesas", "clientes", "pedidos", "resenas"]:
        db[nombre].delete_many({})

    # 1. Platos (menú)
    platos = db["platos"].insert_many([
        {"nombre": "Silpancho", "categoria": "Plato fuerte", "precio": 35.0, "disponible": True},
        {"nombre": "Pique macho", "categoria": "Plato fuerte", "precio": 60.0, "disponible": True},
        {"nombre": "Sopa de maní", "categoria": "Entrada", "precio": 20.0, "disponible": True},
        {"nombre": "Api con pastel", "categoria": "Postre", "precio": 12.0, "disponible": True},
        {"nombre": "Limonada", "categoria": "Bebida", "precio": 8.0, "disponible": False},
    ]).inserted_ids

    # 2. Mesas
    mesas = db["mesas"].insert_many([
        {"numero": 1, "capacidad": 2, "estado": "libre"},
        {"numero": 2, "capacidad": 4, "estado": "ocupada"},
        {"numero": 3, "capacidad": 6, "estado": "reservada"},
        {"numero": 4, "capacidad": 4, "estado": "libre"},
    ]).inserted_ids

    # 3. Clientes
    clientes = db["clientes"].insert_many([
        {"nombre": "Ana Rojas", "telefono": "70011111", "email": "ana@example.com"},
        {"nombre": "Luis Mendoza", "telefono": "70022222", "email": "luis@example.com"},
        {"nombre": "María Quispe", "telefono": "70033333", "email": "maria@example.com"},
    ]).inserted_ids

    # 4. Pedidos (referencian cliente, mesa y platos)
    db["pedidos"].insert_many([
        {
            "cliente_id": clientes[0],
            "mesa_id": mesas[1],
            "items": [
                {"plato_id": platos[0], "cantidad": 2, "precio_unitario": 35.0},
                {"plato_id": platos[3], "cantidad": 2, "precio_unitario": 12.0},
            ],
            "total": 94.0,
            "estado": "en preparación",
            "fecha": datetime(2026, 11, 20, 13, 30),
        },
        {
            "cliente_id": clientes[1],
            "mesa_id": mesas[2],
            "items": [
                {"plato_id": platos[1], "cantidad": 1, "precio_unitario": 60.0},
                {"plato_id": platos[2], "cantidad": 1, "precio_unitario": 20.0},
            ],
            "total": 80.0,
            "estado": "entregado",
            "fecha": datetime(2026, 11, 21, 20, 0),
        },
    ])

    for nombre in ["platos", "mesas", "clientes", "pedidos"]:
        print(f"{nombre}: {db[nombre].count_documents({})} documentos")
    print("Datos de prueba cargados correctamente.")


if __name__ == "__main__":
    seed()
