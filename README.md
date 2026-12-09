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
app.py              arranca la app, registra las rutas y la página 404
database.py         conexión única a MongoDB (función dbConnection)
seed.py             carga datos de ejemplo
crear_indices.py    crea los índices de MongoDB (se puede ejecutar varias veces)
seed_notificaciones.py   crea 25 notificaciones de ejemplo (solo para pruebas y para el video). Con `--vencidas` agrega 3 que el TTL borra en un minuto
utils.py            funciones de apoyo para las búsquedas (sin tildes, rangos)
models/             un archivo por entidad (cliente, mesa, plato, pedido)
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
| `imagenes` | plato_id, tipo (formato), datos (la imagen, guardada en la propia base de datos) |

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
