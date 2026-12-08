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
| GET | `/` | Página de inicio con accesos a las 4 secciones |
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

## Carritos

Las rutas de ver, agregar, cambiar cantidad y quitar responden JSON; la de confirmar responde páginas HTML. Cada cliente tiene un carrito `activo` guardado en la colección `carritos`, por lo que no se pierde al cerrar el navegador. El total se recalcula solo en cada cambio y se actualiza `fecha_actualizacion`.

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/carritos/<cliente_id>` | Carrito activo del cliente (vacío si aún no agregó nada) |
| POST | `/carritos/<cliente_id>/items` | Agrega un plato (`plato_id`, `cantidad`; por defecto 1). Si ya estaba, suma la cantidad. 201 |
| POST | `/carritos/<cliente_id>/items/<plato_id>/cantidad` | Cambia la cantidad de un plato del carrito (`cantidad`, 1 a 99) |
| POST | `/carritos/<cliente_id>/items/<plato_id>/quitar` | Quita el plato del carrito |
| GET | `/carritos/<cliente_id>/confirmar` | Página del carrito con el botón **Confirmar** y la lista de mesas. Si está vacío, muestra el mensaje "Tu carrito está vacío" |
| POST | `/carritos/<cliente_id>/confirmar` | Crea el pedido (estado `pendiente`) con los platos del carrito y redirige (302) a su detalle |

**Confirmar:** pide la mesa (obligatoria). Antes de crear el pedido revalida cada plato contra el menú: si alguno ya no está disponible se quita del carrito, y si cambió el precio se actualiza. En ese caso responde 409, **no crea el pedido** y muestra los cambios con el total nuevo para confirmar de nuevo. Si el carrito está vacío responde 400 con un mensaje claro. Al confirmar, el carrito pasa a `confirmado` (no se borra) y guarda el `pedido_id`; el cliente puede empezar un carrito nuevo.

**Vencimiento:** un carrito `activo` que no cambia en 48 horas se borra solo (índice TTL sobre `fecha_actualizacion`). Los `confirmado` no vencen. MongoDB revisa los vencidos cada ~60 segundos, así que el borrado no es exacto al minuto.

**Reglas:** cada cliente tiene un solo carrito `activo` (índice único parcial en `cliente_id`, creado automáticamente). Cada ítem guarda el nombre y el precio del momento en que se agregó el plato, y no cambian aunque el menú se modifique después.

**Validaciones:** el cliente debe existir (404); el plato debe existir y estar disponible; la cantidad es un entero de 1 a 99 (también en total por plato); el nombre y el precio se toman de la base de datos, no del formulario. Un plato que no está en el carrito responde 404. Archivo: `routes/carritos.py`.

## Búsquedas

- Se ignoran mayúsculas y tildes: buscar `mani` encuentra "Sopa de maní".
- Si un precio o total no es un número, se muestra un aviso y se ignora ese campo.
- Si el mínimo es mayor que el máximo, se muestra un aviso y se ignora el rango.
- Las funciones de apoyo están en `utils.py`.

## Notas

- `<id>` es el identificador de MongoDB (24 caracteres). Si no es válido, la respuesta es 404.
- El navbar usa la función `listar` de cada Blueprint. No se debe renombrar.
