# Documentación de rutas

Todas las rutas devuelven páginas HTML (salvo `/platos/<id>/imagen`, que devuelve una imagen). Cuando una operación termina bien, la app redirige (código 302) a la lista de la entidad.

## Códigos de respuesta

| Código | Cuándo ocurre |
|---|---|
| 200 | La página se muestra bien |
| 302 | Se guardó, editó o eliminó correctamente; redirige a la lista |
| 400 | El formulario tiene un error de validación. Se muestra de nuevo con un mensaje y conserva lo escrito |
| 404 | El registro o la dirección no existe. Muestra la página 404 |
| 409 | No se puede eliminar porque el registro está en uso por un pedido |

## Eliminar: confirmación en dos pasos

En las cuatro secciones, el botón **Eliminar** lleva a `.../<id>/eliminar`.

- `GET .../<id>/eliminar` muestra una página de confirmación ("¿Seguro que quieres eliminar...?"). **No borra nada.** Si el registro está en uso, la página lo explica y no ofrece el botón de borrar.
- `POST .../<id>/eliminar` (botón "Sí, eliminar") borra y redirige a la lista. Si el registro está en uso, responde 409 y no borra.

## General

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/` | Página de inicio con accesos a las secciones y el tablero de platos más vendidos y horas pico |
| POST | `/reportes/platos/actualizar` | Botón "Actualizar tablero": recalcula el top 5 y las ventas por hora, los guarda en `reportes_platos` y vuelve al inicio (302) |
| GET | cualquier ruta inexistente | Página 404 con botón para volver al inicio |

## Clientes

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/clientes/` | Lista de clientes |
| GET | `/clientes/?q=ana` | Busca por nombre (sin importar mayúsculas ni tildes) |
| GET, POST | `/clientes/nuevo` | Formulario y guardado del cliente nuevo |
| GET, POST | `/clientes/<id>/editar` | Formulario con los datos actuales y actualización |
| GET, POST | `/clientes/<id>/eliminar` | Confirmación (GET) y borrado (POST). 409 si tiene pedidos |

**Validaciones:** todos los campos son obligatorios; el teléfono solo admite números, espacios, `+` y `-` (mínimo 6 dígitos); el email debe tener formato válido y no puede repetirse. Archivo: `routes/clientes.py`.

## Mesas

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/mesas/` | Lista de mesas, ordenadas por número |
| GET, POST | `/mesas/nuevo` | Formulario y guardado de la mesa nueva |
| GET, POST | `/mesas/<id>/editar` | Formulario con los datos actuales y actualización |
| GET, POST | `/mesas/<id>/eliminar` | Confirmación (GET) y borrado (POST). 409 si tiene pedidos |

**Validaciones:** el número es un entero mayor que 0 y no puede repetirse; la capacidad es un entero entre 1 y 50; el estado es `libre`, `ocupada` o `reservada`. Archivo: `routes/mesas.py`.

## Platos

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/platos/` | Lista del menú, ordenada por categoría y nombre, con la foto de cada plato |
| GET | `/platos/?q=sopa&precio_min=10&precio_max=50` | Busca por nombre y/o rango de precio (los tres parámetros son opcionales y se pueden combinar) |
| GET, POST | `/platos/nuevo` | Formulario (con subida de imagen) y guardado del plato nuevo |
| GET, POST | `/platos/<id>/editar` | Formulario con los datos actuales; permite cambiar o quitar la imagen |
| GET | `/platos/<id>/imagen` | Devuelve la imagen del plato. 404 si no tiene |
| GET, POST | `/platos/<id>/eliminar` | Confirmación (GET) y borrado (POST). 409 si está en algún pedido |

**Validaciones:** nombre, categoría y precio son obligatorios; el precio es un número mayor que 0 (acepta coma o punto); la descripción es opcional; "Disponible" es un checkbox.

**Imágenes:** formatos JPG, PNG, GIF o WEBP, máximo 2 MB. El formato se comprueba por el contenido del archivo, no por su nombre. La imagen se guarda en MongoDB (colección `imagenes`), así que todo el equipo la ve sin copiar archivos. Si se borra el plato, se borra también su imagen. Archivo: `routes/platos.py`.

## Reseñas

| Método | Ruta | Qué hace |
|---|---|---|
| GET, POST | `/platos/<id>/resenas/` | Reseñas del plato y publicación. 409 si el cliente ya reseñó el plato |
| GET, POST | `/platos/<id>/resenas/<resena_id>/editar` | Cambia estrellas y comentario |
| GET, POST | `/platos/<id>/resenas/<resena_id>/eliminar` | Confirmación (GET) y borrado (POST) de la reseña y su hilo |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas` | Responde a una reseña (`$push`) |
| POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/respuestas` | Responde a una respuesta (`$push`, 2.º nivel) |
| GET, POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/eliminar` | Confirmación y borrado de la respuesta y las suyas (`$pull`) |
| GET, POST | `/platos/<id>/resenas/<resena_id>/respuestas/<respuesta_id>/respuestas/<sub_id>/eliminar` | Confirmación y borrado de una respuesta de 2.º nivel (`$pull`) |

**Validaciones:** estrellas de 1 a 5; comentario opcional de máximo 300 caracteres; en las respuestas, nombre (máximo 60) y texto (máximo 500) obligatorios. No hay inicio de sesión, así que no se comprueba quién edita o elimina. Archivo: `routes/resenas.py`.

## Pedidos

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/pedidos/` | Lista de pedidos, del más reciente al más antiguo |
| GET | `/pedidos/?estado=pendiente` | Filtra por estado (`pendiente`, `en preparación`, `entregado`) |
| GET | `/pedidos/?q=ana&total_min=50&total_max=100` | Busca por nombre del cliente y/o rango de total. Se puede combinar con `estado` |
| GET | `/pedidos/<id>` | Detalle: cliente, mesa, fecha, estado y cada plato con foto, cantidad, precio unitario y subtotal |
| GET, POST | `/pedidos/nuevo` | Formulario y guardado: valida y calcula el total |
| GET, POST | `/pedidos/<id>/editar` | Formulario con los datos actuales; recalcula el total (la fecha no cambia) |
| GET, POST | `/pedidos/<id>/eliminar` | Confirmación (GET) y borrado (POST) |

**Validaciones:** cliente y mesa deben existir; el estado es uno de los tres válidos; al menos un plato con cantidad entre 1 y 99; no se puede pedir un plato no disponible (al editar, se conservan los que el pedido ya tenía). El precio de cada plato se toma de la base de datos, no del formulario. Archivo: `routes/pedidos.py`.

## Reportes

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/reportes/` | Tabla de reportes diarios guardados de los últimos 30 días y hora de la última actualización |
| GET | `/reportes/?desde=2026-11-01&hasta=2026-11-30` | Muestra los reportes guardados dentro del rango |
| POST | `/reportes/actualizar` | Botón "Actualizar reporte": calcula el reporte de cada día del rango (`desde`, `hasta`) y lo guarda con upsert por fecha. Redirige (302) a la lista con ese rango |

**Validaciones:** las dos fechas son obligatorias y válidas; la de inicio no puede ser posterior a la final; el rango no puede pasar de 366 días. Si algo falla, responde 400 con el mensaje y no guarda nada. Si no hay pedidos en el rango, se guardan y muestran los días con todo en cero. Archivos: `routes/reportes.py` y `models/reporte_ventas.py`.

## Tablero de inicio

El tablero de `/` lee el documento guardado en `reportes_platos`; no calcula nada al abrir la página. Si todavía no se generó, muestra un aviso y el botón "Actualizar tablero". Si no hay conexión con la base de datos, el inicio se muestra igual con un aviso. Archivos: `models/reporte_platos.py`, `routes/reportes.py` y `templates/_tablero.html`.
## Notificaciones

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/notificaciones/` | Bandeja: las notificaciones más recientes primero, de 10 en 10 |
| GET | `/notificaciones/?pagina=2` | Muestra la página pedida. Si la página no existe muestra la última; si no es un número, la primera |
| GET | `/notificaciones/?tipo=pedido_creado` | Filtra por tipo (`pedido_creado` o `estado_cambiado`) |
| GET | `/notificaciones/?lectura=no_leidas` | Filtra por estado de lectura (`no_leidas` o `leidas`). Se puede combinar con `tipo` y `pagina` |
| POST | `/notificaciones/<id>/leer` | Marca UNA notificación como leída (`update_one`) y guarda `fecha_lectura`. Vuelve a la misma página con los mismos filtros |
| POST | `/notificaciones/leer-todas` | Marca TODAS las notificaciones sin leer como leídas (`update_many`). Vuelve a la misma página |

Cada notificación indica su tipo, el mensaje, la fecha, si es nueva (sin leer), cuándo se leyó y un enlace al pedido, que se reemplaza por "(pedido eliminado)" cuando el pedido ya no existe. El menú superior muestra en todas las páginas cuántas siguen sin leer (hasta "99+").

**Eliminación automática:** MongoDB borra solo cada notificación 30 días después de la fecha en que se leyó (índice TTL `leidas_ttl` sobre `fecha_lectura`). Las que siguen sin leer no se borran nunca. Archivo: `routes/notificaciones.py`.

## Búsquedas

- Se ignoran mayúsculas y tildes: buscar `mani` encuentra "Sopa de maní".
- Si un precio o total no es un número, se muestra un aviso y se ignora ese campo.
- Si el mínimo es mayor que el máximo, se muestra un aviso y se ignora el rango.
- Las funciones de apoyo están en `utils.py`.

## Notas

- `<id>` es el identificador de MongoDB (24 caracteres). Si no es válido, la respuesta es 404.
- El navbar usa la función `listar` de cada Blueprint. No se debe renombrar.
