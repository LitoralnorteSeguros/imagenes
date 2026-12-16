# Publicador de Instagram y Facebook · Litoral Norte Seguros

Regla de oro: **nada se publica sin que Facundo toque "Aprobar" en el panel "Para aprobar"**
(artifact 4fb573bf-c618-4ed2-a55e-479b29743be8, https://claude.ai/artifact/Aqt7uYdVTJbAUqnmFukigP).
Desde el 16/12/2026 ese panel es el ÚNICO lugar de aprobación. La oficina 3D ya no se usa para publicar.

## Cómo se carga una pieza para aprobar (lo hace el agente que la prepara)
1. Subir cada imagen como JPG 1080x1350 al repo público `LitoralnorteSeguros/imagenes` y usar la URL
   `https://raw.githubusercontent.com/LitoralnorteSeguros/imagenes/<commit>/<ruta>.jpg` (con el commit, no `main`:
   así no la cambia nadie ni la cachea vieja). Si se cambia una imagen, nombre nuevo.
2. Copiar las mismas imágenes dentro del artifact del panel en `media/...` (para que Facundo las vea).
3. Crear en la base del panel `solicitudes/<id>` con:
   - `numero`, `version: 1`, `estado: "pendiente"`, `campana` (título corto), `formato`, `fecha` (ISO UTC, 13:36Z = 10:36 Montevideo, L/M/V)
   - `redes: ["Instagram","Facebook"]`, `texto` (pie de foto), `hashtags` (opcional)
   - `media: [{tipo:"imagen", url:"media/..."}]` (lo que ve Facundo)
   - `publicar: ["https://raw.githubusercontent.com/...jpg", ...]` (lo que sube el publicador, mismo orden; 2 a 10 = carrusel)
   - `aviso` (opcional, una línea si hay algo que Facundo tiene que mirar, ej. "confirmar que la póliza cubre X")
   - `historial: [{fecha, texto}]`
   Para una tarea de Facundo (no se publica): `tipo: "tarea"`, `campana`, `texto`, sin `publicar`.
4. Si se cambia algo de una pieza ya aprobada: subir `version`, `estado: "pendiente"`, borrar `decision`, línea en historial.

## Qué publica el publicador (tarea programada L/M/V 10:36 Montevideo)
Solicitudes con `estado == "programada"`, `decision.tipo == "aprobar"`, `decision.version == version`,
`fecha <= ahora` y `publicar` con al menos una URL. En orden de `fecha`.
Por cada red de `redes` (en minúscula: instagram, facebook):
`python3 publicar.py --imagen URL1 [--imagen URL2 ...] --texto-archivo copy.txt --red RED`
(copy = texto + dos saltos de línea + hashtags si hay). Si falla, parar esa solicitud.
Al terminar: `estado: "publicada"`, `publicadaEn`, `resultados: [{red, id, permalink}]`, línea en historial.
Si falla: `error` (texto corto) y dejar `estado: "programada"`.

## Datos
- IG user id: 17841480900479744 (@litoralnorteseguros). Cupo: 100 posts por 24 h. Página FB 1520096974523456.
- Token: variable `META_TOKEN` del entorno cloud "Litoral Norte". Nunca imprimirlo.
- Instagram solo acepta JPG por la API. Carrusel: 2 a 10 imágenes.
- Verificación sin publicar: `python3 publicar.py --verificar`
