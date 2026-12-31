# Regresión funcional y preparación de pruebas de navegador — 2026-12-30

Alcance: portal público candidato, no aplicación autenticada ni producción. Baseline remoto: 8e58744854d680071c2936db70143d5787e1b5d3. Coincidieron byte a byte las 20 páginas, tres activos y generador local de preview (24 archivos).

## Evidencia ejecutada

- scripts/check_calculadoras.cjs: 49 casos correctos en DOM simulado (coste por ración, ajuste de cantidades, precios unitarios; límites, NaN, infinito, divisores nulos, fracciones de raciones, formato español, envío y borrado del resultado).
- Siete regresiones anteriores correctas: check_editorial_examples.py, check_portal.py, check_privacy.py, check_recetario.cjs, check_portal_preview.py, check_worker_preview.py, check_portal_http.py. Ocho suites ejecutadas en total; la prueba de navegador **no** es una de ellas.
- node --check scripts/check_portal_browser.cjs: sintaxis correcta, no ejecución funcional acreditada.

## Prueba de navegador preparada, no ejecutada

El intento de arranque de Playwright/Chromium falló con código 127: existe /usr/bin/chromium, pero no /usr/lib/chromium/chromium; tampoco hay navegadores Playwright instalados. No confundir la prueba de sintaxis con la comprobación visual. No se instalaron binarios ni se desplegó el portal.

En un entorno que ya disponga de Node, Playwright, Python 3 y Chromium, ejecutar desde la raíz:

    node scripts/check_calculadoras.cjs
    CHROMIUM_PATH=/ruta/a/chromium node scripts/check_portal_browser.cjs

El segundo script genera una copia efímera no indexable, inicia un servidor loopback con rutas permitidas, crea tres contextos limpios (320, 390 y 1440 px), bloquea peticiones externas y service workers y elimina el directorio temporal al finalizar. Prevé comprobar 60 vistas, anchos reales sin desbordamientos, navegación, anclas, filtros, calculadoras, desplazamiento de tabla con teclado, salida PDF, consola, solicitudes externas y almacenamiento/cookies. No abre enlaces fuera del candidato. Todos los datos son ficticios. El script aún requiere depuración si aparece un fallo de ejecución.

Los resultados futuros del navegador no acreditarán por sí solos compatibilidad con Safari/iPhone real, ausencia de rastreo del proveedor de alojamiento, comportamiento HTTPS/CSP real, accesibilidad completa, calidad editorial o aprobación AdSense. Debido al bloqueo de service workers, la comprobación de registros no acredita su comportamiento normal. La vista impresa exige además inspección visual. Mantener todos los controles de publicación sin cambios. No se tocó producción, Premium, Stripe ni Supabase.
