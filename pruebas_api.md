# Colección de pruebas de la API de productos

## Preparación

Los ejemplos usan PowerShell y `curl.exe`. Ajusta `$base` si el servidor escucha en otro puerto y define las credenciales de un superusuario válido.

```powershell
$base = 'http://127.0.0.1:8000'
$env:API_USER = '<usuario-superusuario>'
$env:API_PASSWORD = '<contraseña>'

$login = @{
    username = $env:API_USER
    password = $env:API_PASSWORD
} | ConvertTo-Json -Compress

$tokens = $login | curl.exe -sS -X POST "$base/api/token/" `
    -H 'Content-Type: application/json' --data-binary '@-' | ConvertFrom-Json
$accessToken = $tokens.access
$authHeader = "Authorization: Bearer $accessToken"
```

Para usar la base local del proyecto, primero aplica las migraciones (`.\.venv\Scripts\python.exe manage.py migrate`), crea un superusuario si aún no existe y ejecuta `.\.venv\Scripts\python.exe manage.py runserver`. La respuesta del token de acceso es válida durante cinco minutos.

En PowerShell, los cuerpos JSON se envían por stdin con `--data-binary '@-'` para conservar correctamente las comillas:

```powershell
# 1. Listar todos los productos (público).
curl.exe -sS -w "`nHTTP %{http_code}`n" "$base/api/productos/"

# 2. Escritura sin token: debe rechazarse.
$payload = @{ nombre = 'Sin token'; categoria = 'Pruebas'; precio = '9.99'; stock = 1 } | ConvertTo-Json -Compress
$payload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X POST "$base/api/productos/" `
    -H 'Content-Type: application/json' --data-binary '@-'

# 3. Crear con datos inválidos: precio cero y stock negativo.
$invalidPayload = @{ nombre = 'Inválido'; categoria = 'Pruebas'; precio = '0'; stock = -1 } | ConvertTo-Json -Compress
$invalidPayload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X POST "$base/api/productos/" `
    -H $authHeader -H 'Content-Type: application/json' --data-binary '@-'

# 4. Crear un producto válido. Guarda el id que aparece en la respuesta.
$createPayload = @{ nombre = 'Taladro API'; categoria = 'Herramientas'; precio = '89.90'; stock = 3 } | ConvertTo-Json -Compress
$createPayload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X POST "$base/api/productos/" `
    -H $authHeader -H 'Content-Type: application/json' --data-binary '@-'
$id = 1 # Reemplazar por el id devuelto si no es 1.

# 5. Listar nuevamente y consultar el detalle existente.
curl.exe -sS -w "`nHTTP %{http_code}`n" "$base/api/productos/"
curl.exe -sS -w "`nHTTP %{http_code}`n" "$base/api/productos/$id/"

# 6. Consultar un id inexistente.
curl.exe -sS -w "`nHTTP %{http_code}`n" "$base/api/productos/999999/"

# 7. PUT, PATCH y DELETE sin token deben responder 401.
$replacePayload = @{ nombre = 'Cambio no autorizado'; categoria = 'Pruebas'; precio = '2.00'; stock = 2 } | ConvertTo-Json -Compress
$replacePayload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X PUT "$base/api/productos/$id/" `
    -H 'Content-Type: application/json' --data-binary '@-'
$patchPayload = @{ stock = 10 } | ConvertTo-Json -Compress
$patchPayload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X PATCH "$base/api/productos/$id/" `
    -H 'Content-Type: application/json' --data-binary '@-'
curl.exe -sS -w "`nHTTP %{http_code}`n" -X DELETE "$base/api/productos/$id/"

# 8. Actualizar con token y eliminar con token.
$patchPayload | curl.exe -sS -w "`nHTTP %{http_code}`n" -X PATCH "$base/api/productos/$id/" `
    -H $authHeader -H 'Content-Type: application/json' --data-binary '@-'
curl.exe -sS -w "`nHTTP %{http_code}`n" -X DELETE "$base/api/productos/$id/" -H $authHeader
```

## Resultados ejecutados

Se enviaron las solicitudes con `curl.exe` a `http://127.0.0.1:8765` en un servidor Django local con una base SQLite temporal y un superusuario de prueba. La base del proyecto no se modificó. En cada caso, el código esperado coincidió con el obtenido.

| Prueba | Código esperado | Código obtenido |
|---|---:|---:|
| Obtener token (`POST /api/token/`) | 200 | 200 |
| Listar productos (`GET /api/productos/`) | 200 | 200 |
| Crear sin token (`POST /api/productos/`) | 401 | 401 |
| Crear con precio `0` y stock `-1` | 400 | 400 |
| Crear producto válido | 201 | 201 |
| Listar después de crear | 200 | 200 |
| Consultar detalle existente | 200 | 200 |
| Consultar detalle inexistente | 404 | 404 |
| Actualizar sin token (`PUT`) | 401 | 401 |
| Actualizar sin token (`PATCH`) | 401 | 401 |
| Eliminar sin token (`DELETE`) | 401 | 401 |
| Actualizar con token (`PATCH`) | 200 | 200 |
| Eliminar con token (`DELETE`) | 204 | 204 |

La creación inválida devolvió errores de validación para `precio` y `stock`; las escrituras rechazadas sin token no modificaron el producto.
