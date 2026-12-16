# Tienda de Pianos Melodías Maipú — API REST

La API amplía el proyecto Django existente con Django REST Framework y JWT. Reutiliza los modelos y tablas `Piano`, `Venta` y `DetalleVenta`; no requiere modificar modelos ni generar migraciones para esta ampliación. Las vistas web tradicionales se mantienen disponibles.

## Requisitos e instalación

- Python compatible con Django 6.1.
- MySQL funcionando y una base de datos configurada según `DATABASES` en `modelFormDemo/settings.py`.
- Dependencias instaladas desde este directorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si PowerShell no permite activar el entorno, habilita la ejecución de scripts para tu usuario o ejecuta el intérprete de `.venv` directamente. No subas credenciales de MySQL ni `SECRET_KEY` a un repositorio público.

Antes de iniciar, confirma que MySQL está activo, que la base de datos y el usuario configurados existen y ejecuta las migraciones existentes si la instalación es nueva:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

La API queda disponible en `http://127.0.0.1:8000/api/`. Usa un usuario existente de Django para obtener el token. El modelo de usuario es el estándar de Django.

## Documentación de la API REST

### Autenticación

Solicita el par JWT con `POST /api/token/`:

```json
{
  "username": "tu_usuario",
  "password": "tu_contraseña"
}
```

La respuesta contiene `access` y `refresh`. Para operaciones protegidas, envía el valor de `access` en `Authorization: Bearer <access_token>`. Para renovar el access token, envía `POST /api/token/refresh/` con:

```json
{
  "refresh": "<refresh>"
}
```

Las consultas `GET` de pianos son públicas. Crear, editar y eliminar pianos requieren JWT. Todas las operaciones de ventas y detalles requieren JWT. Si una venta se crea sin `usuario`, se asocia a `request.user`; si se envía, debe ser el ID de un usuario existente.

### Tabla resumen de endpoints

Los URL se muestran relativos al host, por ejemplo `http://127.0.0.1:8000`. Los campos de relaciones (`usuario`, `venta`, `piano`) reciben IDs numéricos. `fecha_venta` es de solo lectura y `subtotal` se calcula como `piano.precio * cantidad`, por lo que ambos se omiten en escrituras.

| Método | URI | Autenticación | Cuerpo esperado | Respuesta / estados principales |
|---|---|---|---|---|
| POST | `/api/token/` | No | `username`, `password` | `200`, credenciales inválidas `401` |
| POST | `/api/token/refresh/` | Refresh JWT | `refresh` | `200`, inválido `401`, ausente `400` |
| GET | `/api/pianos/` | Pública | Ninguno | `200` |
| POST | `/api/pianos/` | JWT: `Bearer <access_token>` | JSON o form-data: `Marca`, `Modelo`, `precio`; opcionales `Imagen`, `descripcion` | `201`, inválido `400`, sin token `401` |
| GET | `/api/pianos/<int:pk>/` | Pública | Ninguno | `200`, ID inexistente `404` |
| PUT | `/api/pianos/<int:pk>/` | JWT: `Bearer <access_token>` | JSON o form-data con campos del piano; `Imagen` y `descripcion` pueden omitirse | `200`, inválido `400`, inexistente `404`, sin token `401` |
| DELETE | `/api/pianos/<int:pk>/` | JWT: `Bearer <access_token>` | Ninguno | `204`, inexistente `404`, sin token `401` |
| GET | `/api/ventas/` | JWT: `Bearer <access_token>` | Ninguno | `200`, sin token `401` |
| POST | `/api/ventas/` | JWT: `Bearer <access_token>` | `total`; opcional `usuario` | `201`, inválido `400`, sin token `401` |
| GET | `/api/ventas/<int:pk>/` | JWT: `Bearer <access_token>` | Ninguno | `200`, inexistente `404`, sin token `401` |
| PUT | `/api/ventas/<int:pk>/` | JWT: `Bearer <access_token>` | `total`; `usuario` opcional | `200`, inválido `400`, inexistente `404`, sin token `401` |
| DELETE | `/api/ventas/<int:pk>/` | JWT: `Bearer <access_token>` | Ninguno | `204`, inexistente `404`, sin token `401` |
| GET | `/api/detalle-ventas/` | JWT: `Bearer <access_token>` | Ninguno | `200`, sin token `401` |
| POST | `/api/detalle-ventas/` | JWT: `Bearer <access_token>` | `venta`, `piano`, `cantidad`; `subtotal` es calculado | `201`, inválido `400`, sin token `401` |
| GET | `/api/detalle-ventas/<int:pk>/` | JWT: `Bearer <access_token>` | Ninguno | `200`, inexistente `404`, sin token `401` |
| PUT | `/api/detalle-ventas/<int:pk>/` | JWT: `Bearer <access_token>` | `venta`, `piano`, `cantidad`; `subtotal` es calculado | `200`, inválido `400`, inexistente `404`, sin token `401` |
| DELETE | `/api/detalle-ventas/<int:pk>/` | JWT: `Bearer <access_token>` | Ninguno | `204`, inexistente `404`, sin token `401` |

### Ejemplos cortos de creación

Crear piano con JSON (para una imagen usa `form-data` con la clave `Imagen`):

```json
{
  "Marca": "Yamaha",
  "Modelo": "U1",
  "precio": 4500000,
  "descripcion": "Piano vertical en excelente estado"
}
```

Crear venta:

```json
{
  "total": 4500000
}
```

Crear detalle de venta:

```json
{
  "venta": 1,
  "piano": 1,
  "cantidad": 1
}
```

En las respuestas de validación `400`, DRF devuelve un objeto JSON con el nombre del campo y su mensaje de error. Una operación `DELETE` exitosa responde sin cuerpo.

## Pruebas en Postman

1. Crea una colección y define `baseUrl` como `http://127.0.0.1:8000`.
2. Ejecuta `POST {{baseUrl}}/api/token/`, selecciona **Body → raw → JSON** y usa el ejemplo de autenticación anterior. Copia `access`.
3. En las peticiones protegidas selecciona **Authorization → Bearer Token** y pega `access`. No agregues el prefijo `Bearer` en el campo que ya tiene ese tipo de autorización.
4. Usa **Body → raw → JSON** para ventas y detalles, y para pianos cuando no se cargue una imagen.

### CRUD de Piano

- **Listar:** `GET {{baseUrl}}/api/pianos/` (público).
- **Consultar:** `GET {{baseUrl}}/api/pianos/1/` (público; cambia el ID por uno existente).
- **Crear con imagen:** `POST {{baseUrl}}/api/pianos/`, con Bearer Token. Selecciona **Body → form-data** y agrega:

  | Key | Tipo | Valor de ejemplo |
  |---|---|---|
  | `Marca` | Text | Yamaha |
  | `Modelo` | Text | U1 |
  | `precio` | Text | 4500000 |
  | `descripcion` | Text | Piano vertical en excelente estado |
  | `Imagen` | File | Selecciona una imagen real, por ejemplo `imagenes/imagenes/Captura_de_pantalla_2026-10-20_215221.png` |

  Postman genera automáticamente `Content-Type: multipart/form-data` y su boundary: no lo escribas manualmente. El archivo queda guardado bajo `MEDIA_ROOT/imagenes/` y se sirve en una URL de medios bajo `/media/`.

- **Editar:** `PUT {{baseUrl}}/api/pianos/1/`, Bearer Token. Usa **form-data** si vas a reemplazar `Imagen`; de lo contrario, **raw → JSON** con los campos que se mantienen o cambian, por ejemplo:

```json
{
  "Marca": "Yamaha",
  "Modelo": "U1",
  "precio": 4700000,
  "descripcion": "Piano vertical revisado"
}
```

- **Eliminar:** `DELETE {{baseUrl}}/api/pianos/1/`, Bearer Token.

### CRUD de Venta

- **Listar/consultar:** `GET {{baseUrl}}/api/ventas/` y `GET {{baseUrl}}/api/ventas/1/` (Bearer Token).
- **Crear:** `POST {{baseUrl}}/api/ventas/`, **raw → JSON**:

```json
{
  "total": 4500000
}
```

  Para una venta asociada explícitamente a un usuario agrega, por ejemplo, `"usuario": 1`. Si se omite, se usa el usuario del token. `fecha_venta` la asigna Django.

- **Editar:** `PUT {{baseUrl}}/api/ventas/1/`, **raw → JSON**:

```json
{
  "total": 4700000
}
```

- **Eliminar:** `DELETE {{baseUrl}}/api/ventas/1/` (Bearer Token).

### CRUD de DetalleVenta

- **Listar/consultar:** `GET {{baseUrl}}/api/detalle-ventas/` y `GET {{baseUrl}}/api/detalle-ventas/1/` (Bearer Token).
- **Crear:** `POST {{baseUrl}}/api/detalle-ventas/`, **raw → JSON**:

```json
{
  "venta": 1,
  "piano": 1,
  "cantidad": 1
}
```

  `subtotal` se calcula en el servidor a partir del precio vigente del piano y la cantidad.
- **Editar:** `PUT {{baseUrl}}/api/detalle-ventas/1/`, **raw → JSON** con `venta`, `piano` y `cantidad`.
- **Eliminar:** `DELETE {{baseUrl}}/api/detalle-ventas/1/` (Bearer Token).

## Pruebas en Bruno

1. Crea una colección Bruno y un entorno con `baseUrl` = `http://127.0.0.1:8000` y `accessToken` = (vacío al inicio).
2. Crea una petición `POST {{baseUrl}}/api/token/` con **Body → JSON** y el cuerpo de credenciales de la sección Autenticación. Copia `access` de la respuesta en `accessToken`.
3. En cada solicitud protegida, configura **Auth → Bearer Token** con `{{accessToken}}`. Usa los mismos métodos, URI y cuerpos de las secciones de CRUD de arriba; Bruno admite el mismo JSON y `multipart/form-data`.
4. En la creación/edición de piano con imagen, configura el cuerpo como **Multipart Form** y marca `Imagen` como tipo archivo apuntando, por ejemplo, a `imagenes/imagenes/Captura_de_pantalla_2026-10-20_215221.png`. Los demás valores son campos de texto. No fuerces manualmente el encabezado `Content-Type`.

Una petición Bruno de ejemplo para crear venta puede guardarse con esta estructura `.bru` (sustituye el cuerpo con el JSON de arriba):

```bru
meta {
  name: Crear venta
  type: http
  seq: 1
}

post {
  url: {{baseUrl}}/api/ventas/
  body: json
  auth: bearer
}

auth:bearer {
  token: {{accessToken}}
}

body:json {
  "total": 4500000
}
```

Para probar el resto, duplica la petición, cambia el método y URI según la tabla y actualiza el JSON si la operación modifica recursos.

## Casos de error obligatorios

- **400 Bad Request:** intenta crear un piano con `"precio": 0` o un valor negativo; crear un detalle con `"cantidad": 0`; omitir `Modelo`/`Marca` del piano, `total` de la venta, o `venta`/`piano` del detalle. El servidor responde con errores de validación por campo.
- **401 Unauthorized:** ejecuta `POST /api/pianos/`, `GET /api/ventas/` o cualquier otra operación protegida sin token (o con token inválido/expirado). Los GET de pianos permanecen públicos.
- **404 Not Found:** consulta, edita o elimina, con autenticación cuando corresponda, un ID inexistente, por ejemplo `GET /api/pianos/999999/`, `PUT /api/ventas/999999/` o `DELETE /api/detalle-ventas/999999/`.

## Recorrido de una petición

1. Postman/Bruno envía HTTP al servidor Django. El enrutador del proyecto incluye las rutas web actuales y las rutas `api/` definidas por la aplicación.
2. Django resuelve la URL hacia una `APIView`. DRF autentica el encabezado Bearer mediante `JWTAuthentication` y aplica los permisos de esa vista. En catálogo de pianos solo los métodos de escritura requieren autenticación; ventas y detalles exigen usuario autenticado.
3. DRF interpreta el cuerpo según el parser: `JSONParser` para JSON y `MultiPartParser`/`FormParser` para el formulario con archivo. El serializer valida nombres, relaciones y reglas de negocio sin alterar el esquema de MySQL.
4. Si hay errores, la vista devuelve `400` con los campos inválidos. Si la fila consultada no existe, devuelve `404`. Si está permitido, el serializer guarda mediante el ORM de Django, que ejecuta las consultas contra MySQL.
5. DRF serializa la instancia o colección a datos JSON y Django la devuelve con el estado HTTP correspondiente (`200`, `201` o `204`). En una carga de imagen, el archivo se guarda en `MEDIA_ROOT`; la base de datos conserva el nombre/ruta asociado al `ImageField` y `MEDIA_URL` lo expone durante el desarrollo.

### Responsabilidad por archivo

- `modelFormDemo/settings.py`: registra DRF y SimpleJWT, define JWT como autenticación predeterminada y configura la ubicación/URL de medios.
- `piano_app/serializers.py`: convierte instancias a JSON y valida los campos, incluyendo el subtotal derivado.
- `piano_app/views.py`: conserva las vistas web y añade las APIViews CRUD, sus estados HTTP, permisos y manejo de IDs inexistentes.
- `piano_app/urls.py`: conserva las URL web, agrega tokens y recursos API, y sirve medios en modo desarrollo.
- `requirements.txt`: declara Django, DRF, SimpleJWT, Pillow y el conector MySQL usado por el proyecto.
- `README.md`: documenta instalación, endpoints, ejemplos y el flujo de la petición.

Para producción, configura HTTPS, `DEBUG=False`, dominios permitidos, almacenamiento de medios apropiado y secretos/credenciales mediante variables de entorno. El servidor de desarrollo `static()` no reemplaza un servidor de archivos de producción.