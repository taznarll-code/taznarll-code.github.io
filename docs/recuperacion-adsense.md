# Recuperación de Google AdSense — Mi Cocina Inteligente

Fecha de apertura: 2026-12-29 (Europe/Madrid). Revisión inicial rechazada por «Contenido de poco valor», según panel aportado por el titular. Propiedad verificada. El correo recibido ese día confirma que se puede solicitar otra revisión tras corregir los problemas. Google no ha identificado URL específicas ni mínimos numéricos.

## Orden de trabajo y criterios de cierre
- [x] Registrar motivo y alcance (portal público de GitHub Pages).
- [ ] Fase 1: corregir mensajes desactualizados de acceso; navegación pública; robots y sitemap; recetas originales y herramientas útiles sin cuenta. Validar enlaces, cálculos, accesibilidad básica y móvil.
- [ ] Fase 2: ampliar guías con ejemplos propios, menús y recetas de calidad; revisión editorial humana, fotos propias o con licencia y sin afirmar pruebas no realizadas; incorporar actualización editorial real.
- [ ] Fase 3: comprobar publicación efectiva, rastreabilidad, Search Console, enlaces y datos estructurados cuando proceda. No generar tráfico artificial. Registrar evidencias y errores.
- [ ] Fase 4: revisar privacidad/consentimiento, políticas AdSense y protocolo de seguridad; no activar anuncios ni incluir scripts publicitarios antes de aprobación y validación de consentimiento.
- [ ] Fase 5: solicitar revisión solo tras validar los criterios, con aprobación del titular y copia de seguridad cifrada antes de cambios de producción. Registrar resultado.

## Protocolo permanente de seguridad (auditoría posterior)
1. Rutas administrativas protegidas.
2. Identificadores y pertenencia de recursos validados (IDOR).
3. Secretos fuera del frontend.
4. Precios calculados en servidor.
5. Cantidades validadas.
6. Pagos verificados por webhook auténtico e idempotente.
7. Cupones de un solo uso, cuando existan.
8. Roles y permisos fijados en servidor.
9. Límites de intentos.
10. Protección ante inyección de instrucciones si existe IA.
11. Escapado/sanitización frente a XSS.
12. Validación de archivos subidos.
13. .env y credenciales fuera de Git e historial.
14. Consultas SQL parametrizadas.
Cada control se etiqueta: verificado, fallo, pendiente o no aplica, con evidencia. Añadir RLS, dependencias, restauración de backup y pruebas de regresión.

## Límites
No modificar Stripe, Supabase, aplicación autenticada ni producción en esta rama. No simular testimonios, precios actuales, autoría o pruebas culinarias. El PC se reserva para lo último. Las cantidades objetivo editoriales son internas, no requisitos oficiales. 
Referencias: https://support.google.com/adsense/answer/7299563?hl=es ; https://developers.google.com/search/docs/fundamentals/creating-helpful-content?hl=es ; https://developers.google.com/search/docs/essentials/spam-policies?hl=es

## Registro de ejecución
- 2026-12-29: diagnóstico confirmado y rama de recuperación abierta. Estado pendiente de pruebas y revisión; sin cambios en producción.

- 2026-12-29: fase 1 en revisión. Creados recetario público (dos fichas originales, no probadas en cocina) y tres calculadoras locales; enlaces de navegación, corrección de mensajes de invitado, robots y sitemap (13 URL). Verificación local: 13 páginas HTML revisadas por parser, H1, etiquetas, IDs y enlaces internos del portal; 14 comprobaciones automatizadas de cálculo/DOM simulado correctas. Verificación remota: 17 archivos coinciden byte a byte con contenido preparado. No se ha comprobado todavía el renderizado en un navegador real ni la publicación, la ruta de la aplicación externa al portal, Search Console ni consentimiento publicitario. No solicitar revisión. Próximo: validar en navegador móvil y escritorio, revisión editorial y ampliar contenido útil.

## Control editorial de cada nueva ficha
- Especificar raciones, cantidades, unidades, pasos, señales de cocción, sustituciones útiles y relación con compras o despensa, evitando repetir texto genérico.
- Distinguir estimaciones, ejemplos didácticos, datos observados y pruebas culinarias efectivamente realizadas.
- No inventar autores, imágenes, reseñas, fechas de prueba ni precios de comercios; añadir fotografías solo cuando haya autorización y describir su procedencia. Registrar revisión editorial y correcciones.
- Comprobar enlaces, título, descripción, URL canónica e inclusión en el sitemap. No publicar páginas de relleno ni generar artículos en masa para superar un número arbitrario.

- 2026-12-29: ampliación editorial de fase 2 en borrador. Añadidas cuatro fichas culinarias (trempó, lentejas con verduras, pasta con tomate y calabacín, patatas al horno) y dos guías enlazadas (plan de tres cenas y coste real de receta). Total: seis recetas, seis guías, tres calculadoras y 19 páginas públicas. Comprobados ejemplos de cantidades compartidas y coste: 500 g tomate, 450 g cebolla, 1.100 g patatas, 75 ml aceite; 3,00 € de ingredientes consumidos / 4 = 0,75 € por ración, envases 13,95 € más condimentos (precios hipotéticos). Añadido scripts/check_portal.py, ejecutado con resultado correcto: 19 páginas y URL canónicas, metadatos, enlaces, anclas, etiquetas e índices. El código de calculadoras no se ha modificado. Falta prueba en navegador real, revisión culinaria y fotografías verificadas, revisión de producción y Search Console. No se ha solicitado otra revisión de AdSense ni activado anuncios.

- 2026-12-29: mejora visual y preparación SEO en borrador. Portada con acceso directo a recetas públicas y a la aplicación; tarjetas con raciones y tiempos orientativos; buscador por título/ingredientes, filtro de plato, estado vacío y limpieza, sin red ni almacenamiento. CSS adaptable y de impresión, navegación contextual visible y anclas de ingredientes/preparación. 12 páginas de detalle con BreadcrumbList JSON-LD concordante con rutas visibles. Sin Recipe JSON-LD hasta disponer de imágenes representativas y revisar fichas, por requerir imagen para los resultados enriquecidos de recetas. Referencias: https://developers.google.com/search/docs/appearance/structured-data/breadcrumb y https://developers.google.com/search/docs/appearance/structured-data/recipe . Pruebas: check_portal.py (19 páginas, 19 URL y 12 rutas estructuradas) y check_recetario.cjs (17 aserciones en DOM simulado) correctas. Cambio de diseño preparado, falta comprobación visual en navegador real. Sin fotos reales verificadas ni pruebas físicas de platos; no se han inventado. No se toca producción, aplicación privada, Stripe o Supabase. Search Console e indexación efectiva siguen pendientes.

- 2026-12-29: fase 3/4, preparación de privacidad y publicación. Navegador cloud confirmó que la portada pública sigue en la versión anterior (modo invitado, sin acceso directo al recetario nuevo). Search Console muestra inicio de sesión, no se verificó la propiedad ni se enviaron URL. En borrador, añadida página de privacidad separada, enlazada desde todos los pies del portal y conservando el ancla histórica de portada. Eliminadas afirmaciones no verificadas sobre funciones internas de la aplicación en el aviso público; falta confirmar responsable y canal privado de derechos. Actualizado sitemap (20 páginas) y añadido scripts/check_privacy.py: comprobación estática de recursos, formularios, marcadores de red y almacenamiento en dos scripts locales, correspondencia meta AdSense/ads.txt. Pruebas locales correctas: check_portal.py (20 páginas), check_privacy.py (20 páginas, 2 scripts), check_recetario.cjs (17 aserciones). No acredita ausencia de cookies en ejecución ni cumplimiento legal. Documentado preflight en docs/preflight-publicacion.md, incluyendo restricciones comerciales de GitHub Pages como condición previa a monetización, CMP, rastreo y verificación real. No se modificó producción, Premium, Stripe ni Supabase; no se solicitó nueva revisión.

- 2026-12-29: preparación de alojamiento alternativo. Cloudflare Pages seleccionado como candidato técnico para portal estático; Render alternativa, Vercel Hobby descartado para uso comercial. Generador de ensayo aislado y regresión en scripts/build_portal_preview.py y scripts/check_portal_preview.py: 26 archivos permitidos, 20 páginas, 3 activos; sin ads.txt, sitemap, scripts de seguimiento ni documentación interna; cabeceras noindex/no-store, página 404 y enlaces absolutos a la app existente. Ensayo offline correcto, fuentes sin cambios, exclusiones y fallos controlados; check_portal.py y check_recetario.cjs también correctos. Manifiesto de la aplicación revisado de forma remota (id/scope/start_url relativos). Plan y riesgos en docs/alojamiento-y-migracion.md. No se ha creado ni desplegado Cloudflare Pages, no se ha contratado dominio, no se ha cambiado producción, Stripe ni Supabase. Pendiente verificación HTTP y navegador real, consentimiento, términos específicos del proveedor, respaldo cifrado/restauración y autorización antes de publicación.

- 2026-12-29: preparación de privacidad y consentimiento. Inspeccionado index.html actual de la aplicación (blob 854703d20aba44d8fda8cadc89005c170bd475c6, 1.390.461 caracteres): sin ocurrencias de adsbygoogle, googlesyndication.com, google-analytics.com, googletagmanager.com, fundingchoicesmessages.google.com ni __tcfapi; una referencia a advertising/status. Indicadores estáticos, no auditoría en ejecución. Registro de tratamiento de la app sigue en borrador y publicidad no aprobada. Documentados inventario preliminar, política conservadora de fallo cerrado, separación web/nativo y matriz de pruebas reales. Añadidos docs/portal-release-gate.json y scripts/check_advertising_release.py: 11 controles de reenvío y otros 5 de activación, pendientes; fixtures de bloqueo (11 aserciones) correctas; ambas fases devuelven 2. Regresión local correcta: 20 páginas y URL, privacidad estática 20 páginas/2 scripts, preview 26 archivos, filtro 17 aserciones. No se configuró CMP ni se activó publicidad, no se tocó producción, Premium, Stripe o Supabase. Nueva revisión no enviada.

- 2026-12-29: comprobación HTTP en producción (solo lectura): cuatro rutas 200 y cinco 404; canonical de app apunta a Worker que responde 200. Añadido ensayo HTTP reproducible: 24 rutas 200 y 8 exclusiones 404 esperadas en servidor local, regresiones previas correctas. Cloudflare existente consultado sin cambios; zonas no verificables (403). Se recomienda evaluar Worker Static Assets separado. Evidencias y límites en [verificacion-http-y-alojamiento.md](verificacion-http-y-alojamiento.md). No se publicó ni solicitó revisión; navegador real, dominio, cabeceras de alojamiento, respaldo y autorización pendientes.

- 2026-12-29: preparado ensayo cifrado de respaldo del portal candidato (40 archivos cotejados con commit inmutable 5bfcd5db18c7823a4ddf9d4e8cb5b3265090ae03). Restauración byte a byte, cinco suites de regresión y ocho pruebas negativas correctas. Script, manifiesto y procedimiento en [respaldo-y-recuperacion.md](respaldo-y-recuperacion.md). Sin clave ni copia de ensayo persistentes. Falta copia definitiva de producción y custodia/recuperación del titular; gate de respaldo sigue pendiente. No se modificaron producción, Supabase ni Stripe.

- 2026-12-30: repetida restauración aislada del manifiesto histórico; 40 blobs coincidentes, cinco suites y ocho negativos correctos. Cuatro nuevos archivos de recuperación y registro verificados byte a byte en GitHub en commit 4b88dac34424f1e68a66feb17671be0e53bbee7a. PR #2 continúa borrador sin fusionar. Consultado commit base cc3a89c0a95f9b4ef55c54cf1b8437b31eff3414: ejecución Public portal integrity (50523016149) completada correctamente; consulta page_build sin ejecuciones. No acredita el commit desplegado. Pendiente identificar origen de publicación, respaldo definitivo de producción y custodia de clave. No se modificó producción ni se reenvió AdSense.
