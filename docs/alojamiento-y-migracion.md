# Alojamiento y migración — decisión provisional, 2026-12-29

## Alternativas
- GitHub Pages: conservar repositorios y control de versiones; sus límites de uso desaconsejan usarlo para un negocio en línea, SaaS comercial o transacciones sensibles. No es el motivo de rechazo de AdSense.
- Cloudflare Pages: candidato preferido para el portal estático, sin funciones. Solicitudes de activos estáticos gratuitas e ilimitadas según documentación, hasta 20.000 archivos y 25 MiB por recurso en Free. Sujeto a condiciones, límites, disponibilidad y cambios; confirmar términos de servicio específicos y cuenta antes de contratar o desplegar.
- Render Static Sites: alternativa con cuota de ancho de banda y minutos de compilación compartida, posibles cargos de exceso. No confundir con servicios de cómputo.
- Vercel Hobby: no apto para el uso comercial planificado según sus términos.

## Ensayo aislado, no publicable como versión final
Ejecutar desde raíz:
```sh
python3 scripts/check_portal_preview.py
python3 scripts/build_portal_preview.py --output /ruta/nueva/preview
```
Genera 26 archivos (20 páginas, 3 activos, 404, robots y cabeceras). El destino debe ser nuevo. No publica, no crea recursos remotos, no requiere credenciales. Lista explícita de archivos; excluye docs, tests, configuración del repositorio, ads.txt, sitemap, secretos, aplicación y ficheros no revisados. Preserva canonical de origen exclusivamente para ensayo; todos los enlaces a la aplicación usan su URL de producción absoluta. Cabeceras y meta noindex; no constituye control de acceso. Si se autoriza alojar el ensayo, usar proyecto separado, acceso restringido y confirmar HTTP real; no activar publicidad ni API. No usar la carpeta de preview como versión comercial. El aviso de alojamiento del ensayo es provisional y deberá ajustarse al proveedor efectivo.

## Separación y orden de migración
1. Elegir dominio y proveedor tras validar términos, privacidad y coste; ninguna compra se ha realizado.
2. Mantener la aplicación y sus URL, sesiones, Stripe y Supabase sin cambios en la fase de portal. El manifiesto de la app (main, revisado el 29-12-2026) declara id, scope y start_url relativos: moverla a otro origen puede afectar instalación PWA, caché y almacenamiento; no sustituir su dominio sin ensayo independiente.
3. Preparar copia cifrada y prueba de restauración. Si se autoriza, alojar preview restringido, comprobar escritorio/móvil, tráfico HTTP y errores, 404, cabeceras, interacción y ausencia de publicidad. Cloudflare Pages redirige .html a URL sin extensión: registrar rutas reales y evitar bucles.
4. Si se decide migrar producción, construir salida distinta de preview con URL canónicas, breadcrumbs, sitemap y enlaces coherentes con URL final efectiva. Comprobar qué URL antiguas están realmente publicadas/indexadas. Diseñar redirecciones donde el proveedor lo permite, sin redirigir genéricamente /mi-cocina-inteligente/ ni el webhook; confirmar capacidad real de GitHub Pages para redirigir antes de prometer 301. Verificar HTTPS, 404 y que noindex ya no aplica antes de indexar. Mantener el sitio previo recuperable. No cambiar DNS o producción sin autorización.
5. Luego auditar la migración futura de la aplicación (si necesaria para explotación comercial): OAuth y URLs de retorno de Supabase, dominios permitidos, CORS, cookies/almacenamiento, manifest, scope, service worker, rutas de Checkout, enlaces de compartir y referidos, datos por usuario, rollback. Mantener el backend y pagos de prueba intactos durante preparación.
6. Confirmar propiedad y rastreo en Search Console y revisar elegibilidad del dominio en AdSense; no asumir que la aprobación se transfiere. Actualizar avisos/CMP y solicitar revisión tras superar controles de calidad y privacidad.

## Referencias oficiales
- https://docs.github.com/es/pages/getting-started-with-github-pages/github-pages-limits
- https://developers.cloudflare.com/pages/functions/pricing/
- https://developers.cloudflare.com/pages/platform/limits/
- https://developers.cloudflare.com/pages/configuration/serving-pages/
- https://developers.cloudflare.com/pages/configuration/headers/
- https://developers.cloudflare.com/pages/configuration/preview-deployments/
- https://render.com/docs/static-sites
- https://render.com/hosting/static-sites
- https://vercel.com/legal/terms
- https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes
