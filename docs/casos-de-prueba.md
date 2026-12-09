# Casos de prueba manuales

**Antes de empezar:** ejecutar `python seed.py` para tener los datos de ejemplo y luego `python app.py`.
Abrir http://localhost:4000.

Cómo usar este documento: seguir los pasos de cada caso, comparar con el resultado esperado y anotar lo que ocurrió en "Resultado obtenido". Marcar "Pasó" con Sí o No.

## Clientes

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| CL-01 | Ver la lista | Entrar a Clientes | Se ven Ana Rojas, Luis Mendoza y María Quispe | | |
| CL-02 | Crear un cliente válido | Nuevo cliente: Pedro Soliz, 70055555, pedro@example.com. Guardar | Vuelve a la lista y aparece Pedro Soliz | | |
| CL-03 | Campo vacío | Nuevo cliente con el nombre vacío. Guardar | No se guarda. Se pide completar el campo | | |
| CL-04 | Email inválido | Nuevo cliente con email "pedro". Guardar | No se guarda. Mensaje de email no válido | | |
| CL-05 | Teléfono inválido | Nuevo cliente con teléfono "abc". Guardar | No se guarda. Mensaje "El teléfono no es válido" | | |
| CL-06 | Email repetido | Nuevo cliente con email ana@example.com. Guardar | No se guarda. Mensaje "Ya existe un cliente con ese email." | | |
| CL-07 | Editar | Editar a Pedro Soliz y cambiar el teléfono. Guardar | La lista muestra el teléfono nuevo | | |
| CL-08 | Editar sin cambiar el email | Editar a Pedro Soliz y cambiar solo el nombre. Guardar | Se guarda (su propio email no cuenta como repetido) | | |
| CL-09 | Eliminar sin pedidos | Eliminar a Pedro Soliz y confirmar | Desaparece de la lista | | |
| CL-10 | Eliminar con pedidos | Eliminar a Ana Rojas y confirmar | No se elimina. Mensaje "tiene pedidos registrados". Sigue en la lista | | |

## Mesas

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| ME-01 | Ver la lista | Entrar a Mesas | Se ven las mesas 1 a 4 con su capacidad y estado | | |
| ME-02 | Crear una mesa válida | Nueva mesa: número 5, capacidad 4, estado libre. Guardar | Aparece la mesa 5 en la lista | | |
| ME-03 | Número repetido | Nueva mesa con número 1. Guardar | No se guarda. Mensaje "Ya existe la mesa 1." | | |
| ME-04 | Número inválido | Nueva mesa con número 0. Guardar | No se guarda. Mensaje de número mayor que 0 | | |
| ME-05 | Capacidad fuera de rango | Nueva mesa con capacidad 100. Guardar | No se guarda. Mensaje de capacidad entre 1 y 50 | | |
| ME-06 | Editar el estado | Editar la mesa 5 y cambiar a reservada. Guardar | La lista muestra "reservada" | | |
| ME-07 | Eliminar sin pedidos | Eliminar la mesa 5 y confirmar | Desaparece de la lista | | |
| ME-08 | Eliminar con pedidos | Eliminar la mesa 2 y confirmar | No se elimina. Mensaje "tiene pedidos registrados" | | |

## Platos

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| PL-01 | Ver la lista | Entrar a Platos | Se ven los 5 platos ordenados por categoría. Limonada aparece como no disponible | | |
| PL-02 | Crear un plato válido | Nuevo plato: Empanada, categoría Entrada, precio 10, Disponible marcado. Guardar | Aparece en la lista como disponible | | |
| PL-03 | Precio con coma | Nuevo plato con precio 45,50. Guardar | Se guarda con precio 45.50 | | |
| PL-04 | Precio cero | Nuevo plato con precio 0. Guardar | No se guarda. Mensaje de precio mayor que 0 | | |
| PL-05 | Precio negativo | Nuevo plato con precio -5. Guardar | No se guarda | | |
| PL-06 | Sin marcar Disponible | Nuevo plato sin marcar el checkbox. Guardar | Aparece con "No" en Disponible | | |
| PL-07 | Editar el precio | Editar Empanada y cambiar el precio a 12. Guardar | La lista muestra 12.00 | | |
| PL-08 | Eliminar un plato libre | Eliminar Empanada y confirmar | Desaparece de la lista | | |
| PL-09 | Eliminar un plato en pedidos | Eliminar Silpancho y confirmar | No se elimina. Mensaje que sugiere marcarlo como no disponible | | |

## Pedidos

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| PE-01 | Ver la lista | Entrar a Pedidos | Se ven los 2 pedidos con cliente, mesa, platos, total y estado | | |
| PE-02 | Filtrar por estado | Hacer clic en "Entregado" | Solo se ve el pedido entregado. "Todos" vuelve a mostrar los 2 | | |
| PE-03 | Crear un pedido válido | Nuevo pedido: cliente Ana Rojas, mesa 4, Silpancho x2 y Api con pastel x1. Guardar | Aparece en la lista con total 82.00 y estado Pendiente | | |
| PE-04 | Plato no disponible | Abrir Nuevo pedido y revisar la tabla de platos | Limonada no aparece | | |
| PE-05 | Sin platos | Nuevo pedido con cliente y mesa pero sin cantidades. Guardar | No se guarda. Mensaje "Agrega al menos un plato al pedido." | | |
| PE-06 | Sin cliente | Nuevo pedido sin elegir cliente. Guardar | No se guarda. Se pide elegir un cliente | | |
| PE-07 | Cantidad excesiva | Nuevo pedido con cantidad 150 en un plato (por ejemplo, borrando el máximo con las herramientas del navegador). Guardar | No se guarda. Mensaje de cantidades entre 1 y 99 | | |
| PE-08 | Editar el estado | Editar el pedido del PE-03 y cambiar a Entregado. Guardar | La lista lo muestra en verde como Entregado | | |
| PE-09 | Editar las cantidades | Editar el mismo pedido y cambiar Silpancho a x3. Guardar | El total se recalcula a 117.00 | | |
| PE-10 | La fecha no cambia al editar | Comparar la fecha del pedido antes y después de editarlo | La fecha es la misma | | |
| PE-11 | Eliminar un pedido | Eliminar el pedido del PE-03 y confirmar | Desaparece de la lista | | |

## Reseñas

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| RE-01 | Crear una reseña | En Platos, clic en "Sin reseñas" de Silpancho. Ana Rojas, 5 estrellas, comentario. Publicar | Aparece la reseña en la lista | | |
| RE-02 | Reseña repetida | Volver a publicar con Ana Rojas en el mismo plato | No se guarda. Mensaje "ya reseñó este plato" | | |
| RE-03 | Promedio | Agregar Luis Mendoza con 4 estrellas y volver al menú | Silpancho muestra 4.5 (2 reseñas) | | |
| RE-04 | Editar | Editar la reseña de Ana y poner 3 estrellas | El promedio pasa a 3.5 | | |
| RE-05 | Eliminar | Eliminar la reseña de Luis y confirmar | Desaparece y el promedio pasa a 3.0 | | |
| RE-06 | Comentario largo | Escribir más de 300 caracteres | El campo no permite pasar de 300 | | |

## Respuestas a reseñas

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| RS-01 | Reseña sin respuestas | Abrir las reseñas de un plato con una reseña nueva | Se ve sin errores y con el enlace "Responder" | | |
| RS-02 | Responder | "Responder", nombre Administrador, texto. Enviar | La respuesta aparece indentada bajo la reseña | | |
| RS-03 | Segundo nivel | "Responder a Administrador", escribir y enviar | Aparece con más indentación y sin opción de responder | | |
| RS-04 | Texto largo | Escribir más de 500 caracteres | El campo no permite pasar de 500 | | |
| RS-05 | Eliminar sub-respuesta | Eliminar la del segundo nivel y confirmar | Solo desaparece esa | | |
| RS-06 | Eliminar respuesta | Eliminar la del primer nivel y confirmar | Desaparece junto con las que tenía debajo | | |

## General

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| GE-01 | Navegación | Hacer clic en cada enlace del navbar | Cada sección carga y su enlace queda resaltado | | |
| GE-02 | Página de inicio | Entrar a `/` | Se ven los 4 accesos a las secciones | | |
| GE-03 | Dirección inexistente | Entrar a `/ruta-que-no-existe` | Página 404 con botón "Volver al inicio" | | |
| GE-04 | Registro inexistente | Entrar a `/clientes/abc/editar` | Página 404 | | |
| GE-05 | Eliminar por la barra de direcciones | Abrir `/clientes/<id>/eliminar` escribiéndolo en el navegador | Error 405. No se elimina nada | | |
| GE-06 | Pantalla pequeña | Reducir el ancho de la ventana | El menú se convierte en botón de hamburguesa y las tablas se desplazan | | |
