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
| CL-09 | Eliminar sin pedidos | Hacer clic en Eliminar junto a Pedro Soliz. Revisar la barra de direcciones. Pulsar "Sí, eliminar" | La URL termina en `/eliminar` y se ve la pregunta de confirmación. Al confirmar, desaparece de la lista | | |
| CL-10 | Eliminar con pedidos | Hacer clic en Eliminar junto a Ana Rojas | La página explica que tiene pedidos registrados y no ofrece el botón de borrar. Sigue en la lista | | |
| CL-11 | Buscar por nombre | En Clientes escribir "ana" y pulsar Buscar | Solo aparece Ana Rojas y se indica "1 de N clientes" | | |
| CL-12 | Búsqueda sin tildes ni mayúsculas | Buscar "MARIA" | Aparece María Quispe | | |
| CL-13 | Búsqueda sin resultados y limpiar | Buscar "zzz" y luego pulsar Limpiar | Primero un mensaje de que no hay coincidencias; luego vuelve la lista completa | | |

## Mesas

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| ME-01 | Ver la lista | Entrar a Mesas | Se ven las mesas 1 a 4 con su capacidad y estado | | |
| ME-02 | Crear una mesa válida | Nueva mesa: número 5, capacidad 4, estado libre. Guardar | Aparece la mesa 5 en la lista | | |
| ME-03 | Número repetido | Nueva mesa con número 1. Guardar | No se guarda. Mensaje "Ya existe la mesa 1." | | |
| ME-04 | Número inválido | Nueva mesa con número 0. Guardar | No se guarda. Mensaje de número mayor que 0 | | |
| ME-05 | Capacidad fuera de rango | Nueva mesa con capacidad 100. Guardar | No se guarda. Mensaje de capacidad entre 1 y 50 | | |
| ME-06 | Editar el estado | Editar la mesa 5 y cambiar a reservada. Guardar | La lista muestra "reservada" | | |
| ME-07 | Eliminar sin pedidos | Hacer clic en Eliminar junto a la mesa 5 y pulsar "Sí, eliminar" | La URL termina en `/eliminar`. Al confirmar, desaparece de la lista | | |
| ME-08 | Eliminar con pedidos | Hacer clic en Eliminar junto a la mesa 2 | La página explica que tiene pedidos registrados y no ofrece el botón de borrar | | |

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
| PL-08 | Eliminar un plato libre | Hacer clic en Eliminar junto a Empanada y pulsar "Sí, eliminar" | La URL termina en `/eliminar`. Al confirmar, desaparece de la lista | | |
| PL-09 | Eliminar un plato en pedidos | Hacer clic en Eliminar junto a Silpancho | La página explica que está en pedidos y sugiere marcarlo como no disponible. No ofrece borrar | | |
| PL-10 | Subir imagen al crear | Nuevo plato con una foto PNG o JPG de menos de 2 MB. Guardar | Se ve una vista previa al elegir el archivo. En la lista aparece la miniatura del plato | | |
| PL-11 | Archivo que no es una imagen | Nuevo plato eligiendo un PDF o un .txt como imagen. Guardar | No se guarda. Mensaje "La imagen debe ser JPG, PNG, GIF o WEBP." | | |
| PL-12 | Imagen demasiado grande | Nuevo plato con una imagen de más de 2 MB. Guardar | No se guarda. Mensaje "La imagen pesa más de 2 MB." | | |
| PL-13 | Cambiar la imagen | Editar el plato del PL-10 y elegir otra imagen. Guardar | La miniatura cambia a la nueva | | |
| PL-14 | Editar sin tocar la imagen | Editar el mismo plato, cambiar solo el precio. Guardar | La imagen se conserva | | |
| PL-15 | Quitar la imagen | Editar el plato, marcar "Quitar la imagen actual". Guardar | La lista muestra el recuadro vacío en lugar de la foto | | |
| PL-16 | La imagen se ve para el resto del equipo | Subir una imagen y abrir la app en la computadora de otro compañero (misma base de datos) | La imagen también aparece | | |
| PL-17 | Buscar por nombre | En Platos escribir "sopa" y pulsar Buscar | Solo aparece Sopa de maní | | |
| PL-18 | Búsqueda sin tildes | Buscar "mani" | Aparece Sopa de maní | | |
| PL-19 | Rango de precio | Precio mínimo 20 y máximo 40. Buscar | Aparecen solo Silpancho (35) y Sopa de maní (20) | | |
| PL-20 | Solo precio mínimo | Precio mínimo 50. Buscar | Aparece solo Pique macho | | |
| PL-21 | Nombre y rango combinados | Nombre "pique" y precio entre 50 y 70 | Aparece Pique macho. Con precio máximo 10 no aparece ningún plato | | |
| PL-22 | Mínimo mayor que máximo | Precio mínimo 50 y máximo 10. Buscar | Aviso de que el mínimo no puede ser mayor que el máximo. Se muestra la lista sin filtrar por precio | | |
| PL-23 | Limpiar la búsqueda | Pulsar Limpiar después de una búsqueda | Vuelve la lista completa | | |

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
| PE-11 | Eliminar un pedido | Hacer clic en Eliminar junto al pedido del PE-03 y pulsar "Sí, eliminar" | La URL termina en `/eliminar`. Al confirmar, desaparece de la lista | | |
| PE-12 | Abrir el detalle haciendo clic | En Pedidos, hacer clic sobre una fila (o en el nombre del cliente o en "Ver") | Se abre `/pedidos/<id>` con el detalle del pedido | | |
| PE-13 | Contenido del detalle | Abrir el detalle del pedido de Ana Rojas | Muestra cliente (nombre, teléfono, email), mesa, fecha, estado, cada plato con foto, cantidad, precio unitario y subtotal, y el total | | |
| PE-14 | Botones del detalle | En el detalle pulsar Editar y luego volver y pulsar Eliminar | Editar abre el formulario del pedido. Eliminar abre la confirmación | | |
| PE-15 | Buscar por cliente | En Pedidos escribir "luis" y pulsar Buscar | Solo aparece el pedido de Luis Mendoza | | |
| PE-16 | Rango de total | Total mínimo 85 y máximo 100. Buscar | Aparece solo el pedido de 94.00 | | |
| PE-17 | Búsqueda y estado juntos | Pulsar "Entregado" y luego buscar "luis" | Aparece el pedido de Luis. Al pulsar otro estado se conserva la búsqueda | | |

## Reportes de ventas

Con los datos de `seed.py`: pedido del 20/11/2026 (94.00, Plato fuerte 70 y Postre 24) y pedido del 21/11/2026 (80.00, Plato fuerte 60 y Entrada 20).

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| RV-01 | Ver la página vacía | Entrar a Reportes antes de generar nada | Aparece el formulario, el mensaje "No hay reportes guardados en este rango" y "todavía no se ha generado ningún reporte" | | |
| RV-02 | Generar un rango | Desde 20/11/2026 hasta 21/11/2026. Pulsar "Actualizar reporte" | Mensaje "2 día(s) calculados". El 20/11 muestra 1 pedido, total 94.00, ticket 94.00; el 21/11 muestra 1 pedido, total 80.00, ticket 80.00 | | |
| RV-03 | Ventas por categoría | Revisar las columnas de categoría del caso RV-02 | 20/11: Plato fuerte 70.00 y Postre 24.00. 21/11: Plato fuerte 60.00 y Entrada 20.00. El resto en 0.00 | | |
| RV-04 | Hora de última actualización | Revisar el texto sobre la tabla | Muestra "Última actualización: dd/mm/aaaa hh:mm:ss" con la hora actual | | |
| RV-05 | Actualizar sin duplicar | Pulsar "Actualizar reporte" otra vez con el mismo rango y revisar `reportes_ventas` en Atlas | Sigue habiendo un solo documento por día y la hora de actualización cambió | | |
| RV-06 | El reporte se recalcula | Crear un pedido nuevo con fecha de hoy, generar un rango que incluya hoy | El reporte de hoy refleja el pedido nuevo | | |
| RV-07 | Rango sin pedidos | Desde 01/01/2026 hasta 03/01/2026. Pulsar "Actualizar reporte" | Sin errores. Se ven 3 filas con todo en 0.00 y el aviso "No hubo pedidos en este rango" | | |
| RV-08 | Fechas incompletas | Borrar la fecha final y enviar (con las herramientas del navegador si el campo es obligatorio) | No se guarda. Mensaje "Elige la fecha de inicio y la fecha final." | | |
| RV-09 | Inicio posterior al final | Desde 22/11/2026 hasta 20/11/2026. Pulsar "Actualizar reporte" | No se guarda. Mensaje de que la fecha de inicio no puede ser posterior a la final | | |
| RV-10 | Rango demasiado largo | Desde 01/01/2020 hasta 01/01/2026. Pulsar "Actualizar reporte" | No se guarda. Mensaje de que el rango no puede pasar de 366 días | | |
| RV-11 | Ver guardados | Cambiar las fechas y pulsar "Ver guardados" | Se muestran solo los reportes ya guardados dentro de ese rango, sin recalcular | | |
| RV-12 | Índice único por fecha | En Atlas abrir `reportes_ventas`, pestaña Indexes | Existe el índice `fecha_unica` (único) sobre `fecha` | | |

## Tablero de inicio (platos más vendidos y horas pico)

Con los datos de `seed.py`: pedido de 13:30 (Silpancho x2 y Api con pastel x2) y pedido de 20:00 (Pique macho x1 y Sopa de maní x1).

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| TB-01 | Tablero sin generar | Entrar a `/` antes de pulsar el botón | Aviso "Todavía no se ha generado el tablero" y botón "Actualizar tablero" | | |
| TB-02 | Generar el tablero | Pulsar "Actualizar tablero" | Vuelve al inicio y se ven el top de platos, el gráfico por hora y la fecha y hora de la última actualización | | |
| TB-03 | Orden del top | Revisar el top de platos | 1. Silpancho (2 vendidos, 70.00), 2. Api con pastel (2, 24.00), 3. Pique macho (1, 60.00), 4. Sopa de maní (1, 20.00). Los empates en cantidad se ordenan por ingresos | | |
| TB-04 | Máximo 5 platos | Crear pedidos con los 5 platos disponibles y uno más nuevo; actualizar | El top muestra como máximo 5 platos | | |
| TB-05 | Horas con $hour | Revisar el gráfico por hora | Barras en las 13 y las 20 horas (1 pedido cada una). El resto de las 24 horas en cero | | |
| TB-06 | Hora pico | Crear dos pedidos más a las 13 h y actualizar | Se indica "Hora pico: 13:00" y su barra se ve en color fuerte | | |
| TB-07 | Resultado guardado | En Atlas abrir `reportes_platos` | Un documento con `_id` "ultimo", `top_platos`, `ventas_por_hora` (24 elementos) y `generado_en` | | |
| TB-08 | Actualizar no duplica | Pulsar "Actualizar tablero" dos veces y revisar `reportes_platos` | Sigue habiendo un solo documento y `generado_en` cambió | | |
| TB-09 | Sin pedidos | Eliminar todos los pedidos y pulsar "Actualizar tablero" | Sin errores. Aviso de que no hay platos vendidos y todas las horas en cero | | |
| TB-10 | Barras proporcionales | Comparar las barras del top | La barra del plato más vendido ocupa todo el ancho y las demás son proporcionales a su cantidad | | |

## Notificaciones

Estas notificaciones se revisan en MongoDB Atlas: Data Explorer, base `restaurante_db`, colección `notificaciones`.

| ID | Caso | Pasos | Resultado esperado | Resultado obtenido | Pasó |
|---|---|---|---|---|---|
| NO-01 | Notificación al crear un pedido | Crear un pedido nuevo (cliente Ana Rojas, mesa 4, Silpancho x2). Abrir la colección `notificaciones` | Aparece un documento con `tipo` "pedido_creado", `leida` false, el `pedido_id` del pedido y en `datos` el cliente, la mesa, el total y `cantidad_platos` | | |
| NO-02 | Notificación al cambiar el estado | Editar ese pedido y cambiar el estado a "en preparación". Guardar | Aparece un segundo documento con `tipo` "estado_cambiado" y en `datos` el `estado_anterior` "pendiente" y el `estado_nuevo` "en preparación" | | |
| NO-03 | Editar sin cambiar el estado | Editar el pedido cambiando solo una cantidad, sin tocar el estado. Guardar | No aparece ninguna notificación nueva | | |
| NO-04 | Los datos sobreviven a la eliminación | Eliminar el pedido de prueba. Revisar `notificaciones` | Las notificaciones siguen ahí y su `mensaje` y `datos` se leen completos | | |
| NO-05 | Índice por fecha descendente | En Atlas abrir la colección `notificaciones` y entrar a la pestaña Indexes | Existe el índice `fecha_desc` sobre el campo `fecha` en orden descendente (-1) | | |
| NO-06 | Crear los índices con el script | Ejecutar `python crear_indices.py` dos veces seguidas | Imprime "Índices creados en: notificaciones (fecha_desc)" las dos veces, sin errores y sin índices duplicados | | |
| NO-07 | El índice se usa al ordenar | En Atlas, en la colección `notificaciones`, buscar con filtro `{}` y ordenar por `{ fecha: -1 }`; pulsar Explain | El plan usa el índice `fecha_desc` (IXSCAN) y no revisa toda la colección | | |
| NO-08 | Ver la bandeja | Entrar a Notificaciones desde el menú | Se ve la lista con el tipo, el mensaje, la fecha y el enlace "Ver pedido" de cada notificación, con las más recientes arriba | | |
| NO-09 | La más nueva aparece primero | Crear un pedido y volver a Notificaciones | La notificación del pedido nuevo está arriba de todas y marcada como "Nueva" | | |
| NO-10 | Paginación de 10 en 10 | Ejecutar `python seed_notificaciones.py` (crea 25) y abrir Notificaciones | La primera página muestra 10 y dice "Página 1 de 3" (o más páginas si ya había otras). "Siguiente" lleva a las 10 siguientes, la última página muestra las restantes, y "Anterior" y "Siguiente" se desactivan en los extremos | | |
| NO-11 | Página que no existe | Abrir `/notificaciones/?pagina=99` y luego `/notificaciones/?pagina=abc` | La primera muestra la última página y la segunda muestra la primera, sin errores | | |
| NO-12 | Contador en el menú | Mirar el menú en cualquier sección (Clientes, Platos, Pedidos...) | "Notificaciones" muestra un número rojo con la cantidad de no leídas. Al crear un pedido y recargar, el número sube en 1 | | |
| NO-13 | Sin notificaciones sin leer | Con la colección vacía (o con todas marcadas como leídas en Atlas), mirar el menú | "Notificaciones" aparece sin ningún número | | |
| NO-14 | Notificación de un pedido eliminado | Eliminar un pedido que tenga notificaciones y abrir la bandeja | Las notificaciones siguen ahí y en lugar de "Ver pedido" dicen "(pedido eliminado)" | | |
| NO-15 | Marcar una como leída | En la bandeja pulsar "Marcar como leída" en una notificación "Nueva" | Vuelve a la bandeja. La notificación ya no dice "Nueva", muestra "Leída el ..." y el número del menú baja en 1. En Atlas el documento tiene `leida` true y `fecha_lectura` | | |
| NO-16 | Marcar todas como leídas | Pulsar "Marcar todas como leídas" | Todas pasan a leídas, el número desaparece del menú y el botón ya no se muestra. En Atlas todas tienen `fecha_lectura` | | |
| NO-17 | Se conserva la página y el filtro | Filtrar por "Sin leer", ir a la página 2 y marcar una como leída | Vuelve a la misma página y con el mismo filtro | | |
| NO-18 | Filtrar por tipo | Elegir "Nuevo pedido" en Tipo y pulsar Filtrar | Solo aparecen notificaciones de ese tipo. La paginación y "Página X de Y" respetan el filtro | | |
| NO-19 | Filtrar por estado de lectura | Elegir "Sin leer" y filtrar; luego "Leídas" | Con "Sin leer" todas dicen "Nueva"; con "Leídas" ninguna | | |
| NO-20 | Filtros combinados | Elegir tipo "Cambio de estado" y estado "Sin leer" | Solo aparecen las que cumplen las dos condiciones y se indica cuántos resultados hay | | |
| NO-21 | Filtros sin resultados y limpiar | Combinar filtros que no coincidan con nada y luego pulsar Limpiar | Primero el mensaje "No hay notificaciones con estos filtros."; luego vuelve la lista completa | | |
| NO-22 | Índice TTL | En Atlas, colección `notificaciones`, pestaña Indexes | Existe `leidas_ttl` sobre `fecha_lectura` con `expireAfterSeconds` 2592000 (30 días) | | |
| NO-23 | Las no leídas no se eliminan | En Atlas revisar una notificación sin leer | No tiene el campo `fecha_lectura`, así que el TTL no la toca aunque tenga más de 30 días | | |
| NO-24 | Eliminación automática | Ejecutar `python seed_notificaciones.py --vencidas`, abrir la bandeja y esperar 2 minutos antes de recargar | Las 3 notificaciones "vencida de ejemplo" desaparecen solas | | |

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
| GE-05 | Abrir /eliminar escribiendo la URL | Escribir `/clientes/<id>/eliminar` en la barra de direcciones | Se muestra la página de confirmación. No se elimina nada hasta pulsar "Sí, eliminar" | | |
| GE-06 | Pantalla pequeña | Reducir el ancho de la ventana | El menú se convierte en botón de hamburguesa y las tablas se desplazan | | |
