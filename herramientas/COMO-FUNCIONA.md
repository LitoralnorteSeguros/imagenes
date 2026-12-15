# Publicador de Instagram y Facebook · Litoral Norte Seguros

Regla de oro: **nada se publica sin que Facundo toque "Dar el OK" en la oficina.**

## Flujo
1. El agente que prepara el post sube la imagen (JPG, 1080x1350) al repo público
   `LitoralnorteSeguros/imagenes` y la URL queda así:
   `https://raw.githubusercontent.com/LitoralnorteSeguros/imagenes/main/<carpeta>/<archivo>.jpg`
2. Crea en la base de la oficina (artifact 92f643d3-f2b7-454b-bbd8-528b7367d8f5) un documento
   `pendientes/pub-<algo>` con:
   - `agente: "calendario"`, `ok: true`, `texto: "Publicar en Instagram: ..."`, `link` (https, vista previa)
   - `creado` (ISO), `resuelto: false`
   - `tipo: "instagram"`, `publicado: false`
   - `posts: [{ "imagen": URL_JPG, "copy": "texto del post" }, ...]` en el orden de publicación
   - `redes: ["instagram", "facebook"]` (si falta, se publica en las dos). Cada post sale en cada red de la lista.
   y pone `agentes/calendario.estado = "esperando"`.
3. Facundo toca **Dar el OK** → la página pone `resuelto: true`.
4. El publicador (si falta publicar.py en project-files, usar la copia del repo: https://raw.githubusercontent.com/LitoralnorteSeguros/imagenes/main/herramientas/publicar.py)
   El publicador (tarea programada o a pedido) busca `pendientes` con `tipo == "instagram"`,
   `resuelto == true` y `publicado != true`. Por cada post, en orden:
   `python3 /mnt/project-files/instagram-publicador/publicar.py --imagen URL --texto-archivo copy.txt --red instagram`
   y después lo mismo con `--red facebook` (Página 1520096974523456).
   (escribir el copy a un archivo temporal). Si un post falla, parar y no seguir con los demás.
5. Al terminar: `publicado: true`, `publicadoEn`, `resultados: [{red, media_id o post_id, permalink}]` en el pendiente,
   y una línea en `agentes/calendario.historial` ("Publicó en Instagram: ..."), estado "listo".
   Si algo falló: `error` en el pendiente y avisar en el proyecto.

## Datos
- IG user id: 17841480900479744 (@litoralnorteseguros). Cupo: 100 posts por 24 h.
- Token: variable `META_TOKEN` del entorno cloud "Litoral Norte" (default del proyecto). Nunca imprimirlo.
- El entorno permite graph.facebook.com. Instagram solo acepta JPG por la API.
- Facebook: usa el token de la Página que se obtiene con /me/accounts (necesita pages_manage_posts en META_TOKEN).
- Verificación sin publicar: `python3 publicar.py --verificar`
