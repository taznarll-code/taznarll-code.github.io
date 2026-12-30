# Respaldo del portal actualmente servido — 2026-12-30

- Repositorio: taznarll-code/taznarll-code.github.io.
- Referencia inmutable de main: cc3a89c0a95f9b4ef55c54cf1b8437b31eff3414.
- Se reconstruyeron 15 archivos desde sus blobs Git, verificando SHA-1 de cada blob.
- Se consultaron 11 rutas públicas por HTTPS: todas devolvieron 200, sin redirección y con bytes idénticos al archivo fijado. Rutas: /, /como-funciona.html, /contacto.html, /quienes-somos.html, /guias/, /guias/comparar-precios.html, /guias/despensa.html, /guias/menu-semanal.html, /guias/tickets.html, /portal.css, /ads.txt.
- La coincidencia identifica el contenido servido de esas rutas, no acredita la configuración o procedencia del despliegue. Settings de Pages no accesible en la sesión consultada.
- Manifiesto fijado: portal-main-manifest.json. Se añadió permiso explícito para .nojekyll y la carpeta .github, sin permitir otros nombres ocultos ni rutas no canónicas.
- Prueba aislada con archivo cifrado temporal y clave aleatoria: 15/15 archivos restaurados byte a byte, verificación original de nueve páginas correcta, diez rutas de manifiesto inseguras rechazadas.
- Regresión del candidato histórico: 40/40 archivos restaurados; cinco suites y ocho negativos correctos.
- No se conserva el cifrado ni la clave temporal. Falta crear la copia definitiva bajo custodia del titular y verificar su recuperación; no equivale a un respaldo definitivo.
- Alcance: exclusivamente portal público. No incluye datos de usuarios, Stripe, Supabase, aplicación privada, DNS ni configuración de alojamiento.
- No se publicó, fusionó ni solicitó revisión de AdSense.

## Próxima condición

Verificar origen/configuración de Pages con sesión autorizada, establecer copia duradera cifrada y custodia separada de clave, y confirmar destino de alojamiento antes de cualquier cambio de producción.
