# Documentación de rutas

Todas las rutas devuelven páginas HTML. Cuando una operación termina bien, la app redirige (código 302) a la lista de la entidad.

## Códigos de respuesta

| Código | Cuándo ocurre |
|---|---|
| 200 | La página se muestra bien |
| 302 | Se guardó, editó o eliminó correctamente; redirige a la lista |
| 400 | El formulario tiene un error de validación. Se muestra de nuevo con un mensaje y conserva lo escrito |
| 404 | El registro o la dirección no existe. Muestra la página 404 |
| 405 | Se usó un método no permitido (por ejemplo, abrir `/eliminar` desde la barra de direcciones) |
| 409 | No se puede eliminar porque el registro está en uso por un pedido |

## General

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/` | Página de inicio con accesos a las 4 secciones |
| GET | cualquier ruta inexistente | Página 404 con botón para volver al inicio |

## Clientes

| Método | Ruta | Qué hace | Archivo |
|---|---|---|---|
| GET | `/clientes/` | Lista de clientes | `routes/clientes.py` |
| GET | `/clientes/nuevo` | Muestra el formulario para crear |  |
| POST | `/clientes/nuevo` | Valida y guarda el cliente nuevo |  |
| GET | `/clientes/<id>/editar` | Muestra el formulario con los datos actuales |  |
| POST | `/clientes/<id>/editar` | Valida y actualiza el cliente |  |
| POST | `/clientes/<id>/eliminar` | Elimina el cliente. Responde 409 si tiene pedidos |  |

**Validaciones:** todos los campos son obligatorios; el teléfono solo admite números, espacios, `+` y `-` (mínimo 6 dígitos); el email debe tener formato válido y no puede repetirse.

## Mesas

| Método | Ruta | Qué hace | Archivo |
|---|---|---|---|
| GET | `/mesas/` | Lista de mesas, ordenadas por número | `routes/mesas.py` |
| GET | `/mesas/nuevo` | Muestra el formulario para crear |  |
| POST | `/mesas/nuevo` | Valida y guarda la mesa nueva |  |
| GET | `/mesas/<id>/editar` | Muestra el formulario con los datos actuales |  |
| POST | `/mesas/<id>/editar` | Valida y actualiza la mesa |  |
| POST | `/mesas/<id>/eliminar` | Elimina la mesa. Responde 409 si tiene pedidos |  |

**Validaciones:** el número es un entero mayor que 0 y no puede repetirse; la capacidad es un entero entre 1 y 50; el estado es `libre`, `ocupada` o `reservada`.

## Platos

| Método | Ruta | Qué hace | Archivo |
|---|---|---|---|
| GET | `/platos/` | Lista del menú, ordenada por categoría y nombre | `routes/platos.py` |
| GET | `/platos/nuevo` | Muestra el formulario para crear |  |
| POST | `/platos/nuevo` | Valida y guarda el plato nuevo |  |
| GET | `/platos/<id>/editar` | Muestra el formulario con los datos actuales |  |
| POST | `/platos/<id>/editar` | Valida y actualiza el plato |  |
| POST | `/platos/<id>/eliminar` | Elimina el plato. Responde 409 si está en algún pedido |  |

**Validaciones:** nombre, categoría y precio son obligatorios; el precio es un número mayor que 0 (acepta coma o punto); la descripción es opcional; "Disponible" es un checkbox.

## Reseñas

| Método | Ruta | Qué hace | Archivo |
|---|---|---|---|
| GET | `/platos/<id>/resenas/` | Reseñas del plato, promedio y formulario | `routes/resenas.py` |
| POST | `/platos/<id>/resenas/` | Valida y guarda la reseña. Responde 409 si el cliente ya reseñó el plato |  |
| GET | `/platos/<id>/resenas/<resena_id>/editar` | Muestra el formulario con los datos actuales |  |
| POST | `/platos/<id>/resenas/<resena_id>/editar` | Valida y actualiza estrellas y comentario |  |
| POST | `/platos/<id>/resenas/<resena_id>/eliminar` | Elimina la reseña y su hilo |  |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas` | Responde a una reseña (`$push`) |  |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/respuestas` | Responde a una respuesta (`$push`, 2.º nivel) |  |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/eliminar` | Elimina la respuesta y las suyas (`$pull`) |  |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/respuestas/<sub_id>/eliminar` | Elimina una respuesta de 2.º nivel (`$pull`) |  |

**Respuestas:** el nombre (máximo 60) y el texto (máximo 500 caracteres) son obligatorios.

**Validaciones:** el cliente debe existir; las estrellas van de 1 a 5; el comentario es opcional, de máximo 300 caracteres. La aplicación no tiene inicio de sesión, así que no comprueba quién edita o elimina.

## Pedidos

| Método | Ruta | Qué hace | Archivo |
|---|---|---|---|
| GET | `/pedidos/` | Lista de pedidos, del más reciente al más antiguo | `routes/pedidos.py` |
| GET | `/pedidos/?estado=pendiente` | Lista filtrada por estado (`pendiente`, `en preparación`, `entregado`) |  |
| GET | `/pedidos/nuevo` | Muestra el formulario para crear |  |
| POST | `/pedidos/nuevo` | Valida, calcula el total y guarda el pedido |  |
| GET | `/pedidos/<id>/editar` | Muestra el formulario con los datos actuales |  |
| POST | `/pedidos/<id>/editar` | Valida, recalcula el total y actualiza (la fecha no cambia) |  |
| POST | `/pedidos/<id>/eliminar` | Elimina el pedido |  |

**Validaciones:** cliente y mesa deben existir; el estado es uno de los tres válidos; al menos un plato con cantidad entre 1 y 99; no se puede pedir un plato no disponible (al editar, se conservan los que el pedido ya tenía). El precio de cada plato se toma de la base de datos, no del formulario.

## Notas

- `<id>` es el identificador de MongoDB (24 caracteres). Si no es válido, la respuesta es 404.
- La eliminación se hace solo por `POST`, desde un botón con confirmación.
- El navbar usa la función `listar` de cada Blueprint. No se debe renombrar.
