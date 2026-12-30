# Worker de ensayo del portal — 2026-12-30

Decisión provisional: evaluar un Worker Static Assets nuevo y exclusivo del portal, sin código servidor, bindings, API, dominio personalizado ni relación con los Workers existentes. No sustituir Cloudflare Pages de Cocina Admin ni la aplicación. No se ha creado recurso alguno ni se ha publicado.

## Construcción reproducible offline
Desde la raíz del repositorio:
```sh
python3 scripts/check_worker_preview.py
python3 scripts/build_worker_preview.py --output /ruta/nueva/fuera-del-repo
```
El resultado contiene assets/ (26 archivos), routes.json (contrato y SHA-256), cloudflare.config.ts.example (plantilla inactiva). Solo assets/ es material de alojamiento. No copiar la raíz del repositorio ni del paquete al directorio público. Los enlaces locales pasan a las rutas limpias de Workers; las canónicas y breadcrumbs conservan el origen público previo deliberadamente para esta versión no indexable. No se cambia el origen de la aplicación. La plantilla usa el formato cf en beta, sin entrypoint; todavía no se ha validado con cf ni desplegado. El nombre propuesto mci-portal-preview no está reservado ni comprobado disponible. La política CSP restringe red, formularios, marcos, scripts y otros recursos; las calculadoras y el filtro se ejecutan localmente con JS externo del mismo origen. Su comportamiento con la CSP en navegador real debe verificarse.

## Prueba y criterios
Regresión offline: 26 archivos con hash; contrato de 24 respuestas exitosas, 23 alias, 9 exclusiones, 8 cabeceras; 4 construcciones negativas. Verificador HTTP probado con respuestas simuladas (positiva, cookies inesperadas y tres orígenes rechazados). Los alias y exclusiones son expectativas, no observaciones Cloudflare. Regresiones previas correctas: 20 páginas y sitemap, privacidad estática, 17 aserciones filtro, preview Pages, 24 respuestas HTTP y 8 exclusiones en servidor local.
Cuando exista un Worker de prueba autorizado, comprobar URL confirmada, restringir acceso antes de compartir, evitar tráfico artificial y ejecutar (solo lectura):
```sh
python3 scripts/check_worker_http.py --origin URL_HTTPS_CONFIRMADA --manifest /ruta/nueva/fuera-del-repo/routes.json
```
El verificador solo permite mci-portal-preview.<subdominio>.workers.dev, no sigue redirecciones, exige bytes y cabeceras esperados y rechaza cookies en respuestas de contenido. Si se usa Cloudflare Access, adaptar el ensayo a un acceso autenticado autorizado sin guardar tokens en Git; no deshabilitar Access para que pase una prueba. La verificación offline no acredita comportamiento de Cloudflare, acceso restringido ni navegador real. Si alguna expectativa HTTP no coincide, conservar evidencia y ajustar el contrato solo tras comprobar documentación y comportamiento real. Verificar manualmente viewport, accesibilidad, consola CSP y calculadoras. Noindex no es autenticación.

## Bloqueos y próximos pasos
cf CLI y navegador local no disponibles en este entorno; no se ha instalado herramienta ni creado servicio. Configuración de acceso, disponibilidad de nombre, términos/coste, dominio final y despliegue quedan pendientes. No aprobar ninguna de las 11+5 condiciones de publicación/publicidad por este ensayo. No migrar dominio, tocar Stripe, Supabase, Premium o solicitar revisión de AdSense. Antes de producir: copia cifrada duradera y autorización del titular, URL canónicas definitivas, revisión editorial real y consentimiento validado.

## Fuentes oficiales
- https://developers.cloudflare.com/workers/static-assets/
- https://developers.cloudflare.com/workers/static-assets/routing/advanced/html-handling/
- https://developers.cloudflare.com/workers/static-assets/routing/static-site-generation/
- https://developers.cloudflare.com/workers/static-assets/headers/
- https://developers.cloudflare.com/cf/projects/cloudflare-config/
