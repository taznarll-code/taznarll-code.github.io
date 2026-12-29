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
