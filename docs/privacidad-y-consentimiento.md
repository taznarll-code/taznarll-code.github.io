# Privacidad y consentimiento — preparación 2026-12-29
## Alcance e inventario preliminar
| Superficie | Tratamiento observado en código/documentación | Pendiente |
|---|---|---|
| Portal público candidato | HTML/CSS y dos JS locales; buscador/calculadoras sin API ni almacenamiento según revisión estática; enlaces externos de navegación; meta de verificación y ads.txt no ejecutables | HTTP real, red/almacenamiento, registros y condiciones del alojamiento final |
| Copia aislada | El generador excluye ads.txt y meta de verificación; noindex/no-store previstos | Comprobar cabeceras reales antes de cualquier ensayo público |
| Aplicación autenticada | Repositorio separado; registro de tratamiento interno en borrador, publicidad no aprobada; frontend remoto revisado por marcadores, sin adsbygoogle ni __tcfapi ni dominios publicitarios/analítica Google examinados | Inventario de ejecución, autenticación, derechos y borrado en servidor; no inferir ausencia de otros rastreadores |
| Empaquetado nativo | Configuración Capacitor iOS/Android presente | Evaluar UMP/SDK y políticas móviles por separado si se monetiza; no aplicar CMP web automáticamente a nativo |

El portal dispone de aviso separado y advierte que los canales públicos de incidencias no son adecuados para datos privados. Confirmar responsable, contacto privado, base jurídica, conservación, destinatarios, transferencias y derechos cuando proceda; no publicar datos personales sin validación del titular. El registro interno de la aplicación no sustituye un aviso público completo. No se modifican la aplicación, trabajadores, Stripe ni Supabase en esta rama.

## Decisión provisional de arquitectura
- No introducir banners ficticios, tags, analítica, iframes publicitarios ni anuncios en el portal candidato actual.
- Valorar Google Privacy & messaging como CMP certificada con IAB TCF para web, tras confirmar alojamiento/dominio elegible. No se ha configurado ni elegido definitivamente. Consent Mode no sustituye a la CMP.
- Política conservadora del proyecto: no solicitar anuncios si no existe decisión válida y permiso suficiente, si se rechaza, si se retira, o si falla la CMP; no usar fallback de anuncios limitados sin evaluación específica. No confundir las conexiones imprescindibles de inicialización de una CMP con solicitudes de anuncios. El comportamiento real del producto elegido deberá verificarse y, si no puede cumplir esa política, mantener publicidad apagada.
- Presentar aceptar, rechazar y gestionar opciones sin favorecer visualmente la aceptación. No condicionar las recetas ni las herramientas gratuitas al consentimiento. Mantener acceso a ajustes de privacidad y cookies en todas las páginas relevantes.
- Publicidad solo en páginas públicas elegibles y con contenido sustancial; excluir pantallas de registro, pagos, errores, perfil, administración y datos domésticos. No confundir pago Premium ni consentimiento publicitario.
- La aprobación de AdSense no implica cumplimiento legal. La revisión de la web sin anuncios y la activación posterior son decisiones separadas.

## Matriz de verificación real (pendiente; no simular resultados)
Registrar versión, URL, navegador, región, fecha, dispositivo, resultado esperado/observado y evidencia minimizada; no guardar cookies, tokens ni datos de usuarios en Git.
| Caso | Resultado requerido por el proyecto |
|---|---|
| Primera visita, sin acción | Contenido utilizable; sin petición de anuncios ni almacenamiento opcional |
| Rechazar todo | Mismo acceso; sin anuncios ni almacenamiento opcional; decisión se conserva según configuración documentada |
| Aceptar | Solo finalidades/proveedores autorizados, en páginas aptas y tras aprobación AdSense |
| Personalizar | Respetar cada finalidad; sin presuponer consentimiento de todas |
| Revocar | Ajustes accesibles; detener nuevas peticiones de anuncios y verificar tratamiento del almacenamiento existente según proveedor |
| CMP bloqueada, lenta o error | Fallo cerrado: sin anuncios; contenido sigue usable |
| Recarga/nueva pestaña, caducidad | Se respeta elección válida; se vuelve a preguntar cuando corresponda; sin permiso válido no se solicitan anuncios |
| Móvil Safari/Chrome y escritorio | Botones legibles, accesibles, misma jerarquía, navegación y foco |
| Región EEE/Reino Unido/Suiza y otras | Verificar cobertura real; fuera de región aplicar defaults conservadores definidos, no asumir que la CMP actualiza usuarios no cubiertos |
| Aplicación web/PWA/nativa | Auditar por separado; no trasladar automáticamente la decisión ni activar SDK de anuncios |

## Registro ejecutable
- docs/portal-release-gate.json conserva 11 controles previos a solicitar revisión y 5 adicionales para activación. Todos están pendientes de evidencia real.
- `python scripts/check_advertising_release.py --self-test` valida estructura y bloqueo con fixtures sintéticas y ejecuta la comprobación estática existente.
- `python scripts/check_advertising_release.py --phase review` y `--phase ads` devuelven 2 mientras existan bloqueos, incluso si pasan las pruebas estáticas. El programa solo evalúa el registro, no constituye una autorización ni un control conectado al despliegue. No publica ni llama a Google. La prueba estática exige que el candidato permanezca sin anuncios; para una futura implementación publicitaria deberá diseñarse y revisarse una puerta de despliegue distinta que valide esa implementación.
- Las evidencias deben referenciar resultados reales; no cambiar estados a verificado por pasar una prueba sintética. Se requiere decisión humana independiente.

## Referencias oficiales
- https://support.google.com/adsense/answer/13554116
- https://support.google.com/adsense/answer/10961068
- https://support.google.com/adsense/answer/10207733
- https://support.google.com/adsense/answer/14852903
- https://www.aepd.es/guias/guia-cookies.pdf
