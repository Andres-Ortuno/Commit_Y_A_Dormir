# commit-y-a-dormir

Aplicación web para gestionar un restaurante: clientes, mesas, menú de platos y pedidos.
Hecha con **Python**, **Flask** y **MongoDB Atlas**, con plantillas **Jinja2** y **Bootstrap 5**.

**Equipo:** Andres, Benjamin, Gonzalo y Sebastian.

## Funciones

| Sección | Qué permite |
|---|---|
| Clientes | Crear, listar, editar y eliminar clientes (nombre, teléfono, email). Búsqueda por nombre |
| Mesas | Crear, listar, editar y eliminar mesas (número, capacidad, estado) |
| Platos | Gestionar el menú (nombre, descripción, categoría, precio, disponibilidad) con foto. Búsqueda por nombre y rango de precio |
| Pedidos | Crear pedidos eligiendo cliente, mesa y platos. El total se calcula solo. Filtro por estado, búsqueda por cliente y rango de total, y detalle completo al hacer clic en un pedido |
| Notificaciones | Bandeja con las más recientes primero (10 por página), contador de no leídas en el menú, filtros por tipo y estado, y marcar como leídas. Las leídas se eliminan solas a los 30 días |
| Inicio | Tablero con el top 5 de platos más vendidos y los pedidos por hora (hora pico), con gráficos sencillos y botón "Actualizar tablero" |
| Reportes | Reporte de ventas por día (total, cantidad de pedidos, ticket promedio y ventas por categoría). Se calcula con un pipeline de agregación y se guarda por fecha. Botón "Actualizar reporte" con rango de fechas |
| Notificaciones | Bandeja con las más recientes primero (10 por página) y contador de no leídas en el menú |
| Reseñas | Calificar un plato de 1 a 5 estrellas con comentario (una por cliente y plato), editar, eliminar e hilo de respuestas de hasta 2 niveles |

## Requisitos

- Python 3.10 o superior
- Git
- Una base de datos en [MongoDB Atlas](https://www.mongodb.com/atlas) (plan gratuito)
- Conexión a internet

## Notas de uso

- **Eliminar:** el botón lleva a una página `.../eliminar` que pide confirmación. No se puede eliminar un cliente, mesa o plato que esté en algún pedido.
- **Imágenes de platos:** JPG, PNG, GIF o WEBP de hasta 2 MB. Se guardan en MongoDB, así que todo el equipo las ve sin copiar archivos.
- **Búsquedas:** no distinguen mayúsculas ni tildes.

## Instalación

1. **Clonar el repositorio** y entrar a la carpeta donde está `app.py`:
   ```bash
   git clone https://github.com/Andres-Ortuno/Commit-Y-A-Dormir.git
   cd Commit-Y-A-Dormir
   ```
2. **(Opcional) Crear un entorno virtual:**
   ```bash
   python -m venv venv
   venv\Scripts\activate          # en Mac/Linux: source venv/bin/activate
   ```
3. **Instalar las librerías:**
   ```bash
   python -m pip install -r requirements.txt
   ```
4. **Crear el archivo `.env`** en la misma carpeta que `app.py`. Copia `.env.example` como `.env` y completa:
   ```
   MONGO_URI=la-cadena-de-conexion-de-Atlas
   DB_NAME=restaurante_db
   ```
5. **Cargar los datos de prueba** (opcional, pero recomendado para ver la app con datos):
   ```bash
   python seed.py
   ```
   > Cuidado: `seed.py` **borra** todo lo que haya en las colecciones antes de insertar los datos de ejemplo.
6. **Ejecutar la aplicación:**
   ```bash
   python app.py
   ```
   Abre http://localhost:4000 en el navegador. Para detenerla, presiona `Ctrl+C`.

## Configurar MongoDB Atlas

1. Crea una cuenta y un clúster gratuito en Atlas.
2. En **Database Access**, crea un usuario con contraseña (mejor sin símbolos especiales).
3. En **Network Access**, agrega tu IP (o permite cualquier IP mientras dure el proyecto).
4. En **Connect → Drivers**, copia la cadena `mongodb+srv://...` y reemplaza `<db_password>` por la contraseña.
5. Pégala en `MONGO_URI` dentro de tu `.env`.

La cadena de conexión **nunca** se sube al repositorio. Se comparte por mensaje privado.

## Estructura del proyecto

```
app.py              arranca la app, registra las rutas, el tablero de inicio y la página 404
database.py         conexión única a MongoDB (función dbConnection)
seed.py             carga datos de ejemplo
crear_indices.py    crea los índices de MongoDB (se puede ejecutar varias veces)
seed_notificaciones.py   crea 25 notificaciones de ejemplo (solo para pruebas y para el video). Con `--vencidas` agrega 3 que el TTL borra en un minuto
utils.py            funciones de apoyo para las búsquedas (sin tildes, rangos)
models/             un archivo por entidad (cliente, mesa, plato, pedido, notificación, reporte de ventas)
routes/             un archivo por entidad (Blueprint de Flask con el CRUD)
templates/          base.html, 404.html, index.html y una carpeta por entidad
static/css/         estilos propios (estilos.css)
docs/               documentación de rutas y casos de prueba
```

## Datos que guarda cada colección

| Colección | Campos |
|---|---|
| `clientes` | nombre, telefono, email |
| `mesas` | numero, capacidad, estado (libre, ocupada, reservada) |
| `platos` | nombre, descripcion, categoria, precio, disponible, tiene_imagen, imagen_v |
| `pedidos` | cliente_id, mesa_id, items (plato_id, cantidad, precio_unitario), total, estado (pendiente, en preparación, entregado), fecha |
| `notificaciones` | tipo (pedido_creado o estado_cambiado), mensaje, pedido_id, leida, fecha, fecha_lectura (solo cuando se lee), datos (campos propios de cada tipo) |
| `reportes_platos` | top_platos (plato_id, nombre, cantidad, ingresos), ventas_por_hora (hora, pedidos, ingresos), generado_en |
| `reportes_ventas` | fecha (día), total_ventas, cantidad_pedidos, ticket_promedio, ventas_por_categoria, actualizado_en |
| `notificaciones` | tipo (pedido_creado o estado_cambiado), mensaje, pedido_id, leida, fecha, datos (campos propios de cada tipo) |
| `imagenes` | plato_id, tipo (formato), datos (la imagen, guardada en la propia base de datos) |
| `resenas` | plato_id, cliente_id, estrellas, comentario, fecha, respuestas (_id, autor, texto, fecha y sus propias respuestas). Índice único (plato_id, cliente_id) |

## Ejemplo de documento de la colección `notificaciones`

```json
{
  "tipo": "estado_cambiado",
  "mensaje": "El pedido de Ana Rojas (mesa 2) pasó de \"pendiente\" a \"en preparación\"",
  "pedido_id": "ObjectId(...)",
  "leida": false,
  "fecha": "2026-12-02T14:30:00Z",
  "datos": {
    "cliente": "Ana Rojas",
    "mesa": 2,
    "total": 94.0,
    "estado_anterior": "pendiente",
    "estado_nuevo": "en preparación"
  }
}
```

Cada tipo de notificación trae sus propios campos dentro de `datos` (por ejemplo, `pedido_creado` guarda `cantidad_platos` y `estado_cambiado` guarda `estado_anterior` y `estado_nuevo`). Es una de las ventajas del modelo de documentos: no hace falta una columna para cada campo posible.

### Índices

| Colección | Índice | Para qué sirve |
|---|---|---|
| `notificaciones` | `fecha_desc` (campo `fecha`, de más nueva a más antigua) | Mostrar las notificaciones más recientes primero sin ordenar toda la colección |
| `notificaciones` | `leidas_ttl` (TTL sobre `fecha_lectura`, 30 días) | MongoDB elimina solo cada notificación 30 días después de haberse leído. Las que están sin leer nunca se borran |

Los índices se crean solos al guardar la primera notificación después de arrancar la app. También se puede crear a mano con `python crear_indices.py`.

## Reporte de ventas por día (`reportes_ventas`)

Cada documento es el resumen de un día. Se calcula a partir de `pedidos` con dos pipelines de agregación (`$match` por rango de fechas y `$group` por día; el de categorías usa además `$unwind` y `$lookup` a `platos`) y se guarda con **upsert por fecha**: si el día ya tenía reporte, se actualiza; si no, se crea. Por eso se puede pulsar "Actualizar reporte" las veces que haga falta sin duplicar datos.

```json
{
  "fecha": "2026-11-20T00:00:00Z",
  "total_ventas": 94.0,
  "cantidad_pedidos": 1,
  "ticket_promedio": 94.0,
  "ventas_por_categoria": {"Entrada": 0.0, "Plato fuerte": 70.0, "Postre": 24.0, "Bebida": 0.0},
  "actualizado_en": "2026-12-07T10:15:00Z"
}
```

- Se cuentan **todos los pedidos** del día, sin importar su estado.
- Los días sin pedidos se guardan con todo en cero (sin errores).
- Índice `fecha_unica` (único, sobre `fecha`): garantiza un solo reporte por día y hace posible el upsert.
- Código: `models/reporte_ventas.py` (pipelines) y `routes/reportes.py`.

## Platos más vendidos y horas pico (`reportes_platos`)

El tablero de la página de inicio se calcula con dos pipelines de agregación sobre `pedidos` (`models/reporte_platos.py`). El resultado se guarda en la colección `reportes_platos` como **un solo documento** (`_id: "ultimo"`) que se reemplaza (upsert) cada vez que se pulsa "Actualizar tablero". Incluye `generado_en`, la fecha y hora de generación.

**Pipeline 1: top 5 de platos** (cantidad e ingresos)

```python
[
  {"$unwind": "$items"},                                   # un documento por cada plato del pedido
  {"$group": {"_id": "$items.plato_id",                    # agrupa por plato
              "cantidad": {"$sum": "$items.cantidad"},
              "ingresos": {"$sum": {"$multiply": ["$items.cantidad", "$items.precio_unitario"]}}}},
  {"$sort": {"cantidad": -1, "ingresos": -1, "_id": 1}},   # más vendido primero; si empatan, más ingresos
  {"$limit": 5},                                           # solo el top 5
  {"$lookup": {"from": "platos", "localField": "_id",      # trae el nombre del plato
               "foreignField": "_id", "as": "plato"}}
]
```

**Pipeline 2: ventas por hora**

```python
[
  {"$group": {"_id": {"$hour": "$fecha"},                  # hora del pedido (0 a 23)
              "pedidos": {"$sum": 1},
              "ingresos": {"$sum": "$total"}}},
  {"$sort": {"_id": 1}}
]
```

Después de los pipelines, el código completa las 24 horas (las que no tienen pedidos quedan en cero), de modo que el gráfico siempre muestra el día completo.

```json
{
  "_id": "ultimo",
  "top_platos": [{"plato_id": "ObjectId(...)", "nombre": "Silpancho", "cantidad": 2, "ingresos": 70.0}],
  "ventas_por_hora": [{"hora": 13, "pedidos": 1, "ingresos": 94.0}],
  "generado_en": "2026-12-07T10:15:00Z"
}
```

- Se cuentan **todos los pedidos**, sin importar su estado ni su fecha.
- `$hour` usa la hora tal como se guardó el pedido (hora del servidor, sin conversión de zona horaria).
- Sin pedidos: el top queda vacío y las 24 horas en cero, sin errores.
- Esta colección no necesita índices: se busca siempre por `_id`.

## Documentación

- Rutas de la aplicación: [`docs/rutas.md`](docs/rutas.md)
- Casos de prueba manuales: [`docs/casos-de-prueba.md`](docs/casos-de-prueba.md)

## Flujo de trabajo del equipo

1. Una rama por tarjeta de Trello, creada desde `develop`: `feature/pedidos`, `feature/clientes`, etc.
2. Commits pequeños y con mensaje claro.
3. Pull request hacia `develop`.
4. Otro compañero lo revisa. Nadie hace merge de su propio PR.

## Problemas frecuentes

| Mensaje | Causa y solución |
|---|---|
| `ModuleNotFoundError: No module named 'dotenv'` (o `flask`, `pymongo`, `certifi`) | Faltan las librerías: `python -m pip install -r requirements.txt` |
| `Falta la variable MONGO_URI en el archivo .env` | El `.env` no existe, no está guardado o está en otra carpeta. Debe estar junto a `app.py` |
| `Error de conexión con la base de datos` | Contraseña mal copiada en la cadena, o tu IP no está permitida en Network Access de Atlas |
| `No module named 'database'` o `'routes'` | `app.py` no está en la misma carpeta que `database.py` y `routes/`. Ejecuta `python app.py` desde esa carpeta |
| Las listas salen vacías | Falta cargar los datos: `python seed.py` |
