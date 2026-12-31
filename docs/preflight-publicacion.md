# Preflight de publicación y monetización — 2026-12-29
## Evidencia y bloqueos
| Control | Estado | Evidencia |
|---|---|---|
| Portada en producción | Observado | Navegador cloud: sigue indicando modo invitado; no aparecen recetas ni herramientas públicas de la rama. No es un fallo de despliegue: el PR sigue en borrador. |
| Portal candidato | Verificado estáticamente | 20 páginas y 20 URL, 2 scripts locales, 12 rutas estructuradas, 17 aserciones del filtro. |
| Identificador AdSense | Verificado en código | Meta de portada coincide con ads.txt. No acredita autorización de Google ni entrega HTTP. |
| Search Console | Pendiente | El acceso cloud muestra página de inicio de sesión; sin ver datos privados. |
| Privacidad | Parcial | Página separada y comprobación estática. Pendiente inventario de datos real, revisión de cookies y almacenamiento en navegador limpio, responsable y contacto privado verificado. |
| Hosting comercial | Bloqueo para monetización | GitHub Pages limita uso para negocios, comercio electrónico y SaaS comercial. Revisar elegibilidad del uso previsto con GitHub o trasladar a alojamiento compatible antes de activar monetización. No es el motivo de rechazo comunicado por Google. |
| AdSense | Rechazo documentado | Captura del titular: contenido de poco valor. No se ha solicitado nueva revisión. |
| Aplicación / Stripe / Supabase | Fuera de alcance de esta rama | No se modifican. Auditar aparte. |

## Criterios de paso, en orden
1. Revisar fichas y guías con el titular; no afirmar pruebas culinarias que no se han realizado. Confirmar canal privado de privacidad, identidad del responsable cuando proceda y contenido de avisos aplicables. Comparar alojamiento actual y alternativo, costes, límites y procedimiento de migración, sin contratar ni mover nada.
2. Obtener copia cifrada y verificar restauración antes de cualquier intervención de producción. Revisar PR con el titular y recibir autorización expresa para publicar. No fusionar por automatismo.
3. Probar en navegador real móvil y escritorio: navegación, lectura, búsqueda y filtros, calculadoras, acceso a aplicación, enlaces de soporte y privacidad, consola sin errores, red y almacenamiento de primera visita. Comprobar HTTP, sitemap y robots, ads.txt, URLs canónicas, HTTPS y versión de producción. Verificar que la publicación de un portal no rompe el subdirectorio de aplicación.
4. En https://search.google.com/search-console seleccionar propiedad URL-prefix exacta https://taznarll-code.github.io/ (o el dominio acordado si se migra). Confirmar propiedad y acceso, registrar informe de indexación y problemas existentes. Solo tras publicación, enviar sitemap.xml y comprobar su lectura; inspeccionar portada, /recetas/, /herramientas/, /guias/ y una ficha. Registrar rastreo, canonical declarado/elegido, indexación y cualquier error. Solicitar rastreo solo para páginas clave actualizadas, sin reiterarlo. No confundir rastreado con aprobado en AdSense.
5. CMP: inventario de finalidad, proveedores, plazos, transferencias y opciones de consentimiento; verificar en entorno de ensayo. AdSense requiere CMP certificada que integre IAB TCF para anuncios personalizados en EEE, Reino Unido y Suiza. Considerar Privacidad y mensajes de Google; no activar nada todavía. Rechazar y aceptar con igual accesibilidad/visibilidad, configuración y revocación fáciles; no usar la navegación como consentimiento. Antes de activar tags comprobar comportamiento sin interacción, rechazo, aceptación y retirada. No asumir que una CMP certificada acredita cumplimiento legal.
6. Confirmar políticas, calidad original, navegación y accesibilidad; registrar evidencias de versión pública y decisión del titular. Solicitar revisión en AdSense solo tras superar controles. No prometer aprobación ni tráfico. No generar tráfico artificial. Mantener Premium comercial deshabilitado hasta validación independiente.

## Fuentes oficiales
- https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl
- https://support.google.com/adsense/answer/13554116
- https://support.google.com/adsense/answer/11546682
- https://www.aepd.es/guias/guia-cookies.pdf
- https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features

## Resultado de preparación de alojamiento
El candidato Cloudflare Pages y el ensayo offline aislado se detallan en [alojamiento-y-migracion.md](alojamiento-y-migracion.md). El generador de preview no es un despliegue. Queda pendiente autorización y ensayo HTTP real; no se ha desbloqueado la monetización.

## Resultado de preparación de consentimiento
Ver [privacidad-y-consentimiento.md](privacidad-y-consentimiento.md) y el registro evaluable [portal-release-gate.json](portal-release-gate.json). Se verificó el bloqueo offline: 11 controles previos a reenvío, 16 para monetización (incluidos los 11 anteriores). No es una integración CMP ni una barrera conectada a CI/despliegue. Mantener apagado hasta pruebas reales y autorización.
