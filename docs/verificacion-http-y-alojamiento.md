# Verificación HTTP y alojamiento — 2026-12-29
## Producción observada (GET, solo lectura)
Origen: https://taznarll-code.github.io
| Ruta | Estado |
|---|---|
| / | 200 |
| /mi-cocina-inteligente/ | 200 |
| /guias/ | 200 |
| /ads.txt | 200 |
| /robots.txt | 404 |
| /sitemap.xml | 404 |
| /recetas/ | 404 |
| /herramientas/ | 404 |
| /privacidad.html | 404 |

El portal público todavía es anterior al PR #2. El ads.txt servido contiene un registro Google DIRECT y la portada contiene una meta de verificación; no prueba aprobación. Las respuestas exitosas revisadas no presentaron Set-Cookie; no acredita ausencia de cookies en ejecución. La aplicación en GitHub declara canonical a https://mi-cocina-inteligente.taznarll.workers.dev/; ese destino también respondió 200 y declara canonical a sí mismo. No modificarlo sin revisión independiente de PWA, autenticación e indexación. Las cinco rutas ausentes son un hallazgo de rastreabilidad, no prueba de la causa exacta de la decisión de AdSense.

## Ensayo reproducible
Desde raíz:
```sh
python3 scripts/check_portal_http.py
python3 scripts/check_portal_http.py --live
```
El primer comando genera el preview temporal, sirve solo esa carpeta por loopback y comprueba 24 rutas exitosas y 8 respuestas 404 esperadas. Resultado: correcto. No toca producción. El segundo registra nueve GET al sitio actual y devuelve 2 si no son todos 200 (esperado antes de publicar); no es un gate completo. El servidor local no reproduce cabeceras, redirects ni 404 personalizada de Cloudflare. No se pudo ejecutar Chromium local por ausencia de su binario; interfaz real y comportamiento de scripts pendientes.

## Alojamiento
La cuenta Cloudflare consultada en modo lectura ya contiene Cocina Admin (Pages) y el Worker de la aplicación. La consulta de zonas devolvió 403 por falta de permiso; no se ha determinado disponibilidad de dominios. No se crearon recursos, no se cambió DNS ni se tocó el alojamiento existente.
Recomendación actualizada: evaluar un Worker separado con Static Assets para el nuevo portal, dado que Cloudflare recomienda Workers para nuevos proyectos. No reutilizar ni alterar el Worker de la app ni Cocina Admin. La salida de preview existente se diseñó inicialmente para Pages, no es un despliegue Worker probado. Para el ensayo Worker, definir explícitamente tratamiento de HTML, 404 real, cabeceras y acceso restringido; noindex no equivale a protección de acceso. Los activos estáticos tienen solicitudes gratuitas según documentación, pero confirmar plan, condiciones de uso y recursos dinámicos antes de contratar. No dar por elegible un subdominio workers.dev en AdSense; confirmar dominio concreto con Google.
Mantener controles de publicación/reenvío en pendiente hasta restauración de respaldo, pruebas reales, revisión y autorización. No publicar ni solicitar revisión de AdSense.

## Referencias oficiales
- https://developers.cloudflare.com/workers/static-assets/
- https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/
- https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/
- https://developers.cloudflare.com/workers/static-assets/routing/advanced/not-found-handling/
- https://developers.cloudflare.com/workers/configuration/routing/custom-domains/
- https://support.google.com/adsense/answer/7584263
- https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes
