# Revisión editorial del portal — 2026-12-30

Motivo: rechazo de AdSense por contenido de poco valor. Se prioriza la utilidad para el hogar (no el número de páginas ni de palabras). Revisión del borrador, no del sitio publicado. Fuentes: [Preparar las páginas para AdSense](https://support.google.com/adsense/answer/7299563?hl=es), [Contenido útil y fiable](https://developers.google.com/search/docs/fundamentals/creating-helpful-content?hl=es), [Políticas para editores](https://support.google.com/adsense/answer/10502938?hl=es).

## Inventario y criterios pendientes

| Ficha | Aporte específico revisado | Próxima evidencia |
|---|---|---|
| Tumbet | Capas, ajustes según verdura y tamaño de fuente | Cocinar, pesar aceite utilizado, fotografiar con permiso |
| Garbanzos | Aprovechamiento de verduras y coste por peso escurrido | Cocinar, contrastar etiqueta y cantidades |
| Trempó | Textura, reparto de aliño y aprovechamiento | Cocinar, verificar raciones y fotografía |
| Lentejas | Espesor mediante patata; cantidades cotejadas con guía | Cocinar, registrar tiempo y resultado |
| Pasta | Manejo de agua de cocción y sobrantes; cantidades cotejadas | Cocinar, registrar tiempo, coste real y sobrantes |
| Patatas al horno | Cocción escalonada de patata y hortalizas; cantidades cotejadas | Cocinar, registrar equipo, raciones y resultado |
| Despensa | Inventario por cantidades y ejemplos de revisión | Ensayar con inventario real anonimizado |
| Menú semanal | Cantidades compartidas, inventario y raciones | Validar con un hogar voluntario |
| Comparación de precios | Diferencia entre unidad, formatos y desplazamiento | Contrastar ejemplo con precios observados, sin afirmar vigencia |
| Tickets | Fotografías útiles y ejemplo ficticio de descuento asignado | Probar con recibo cedido y redactado; validar contra original |
| Tres cenas | Nueva tabla con 10 ingredientes, existencias, faltantes, envases, sobrantes, coste | Contrastar compra real y cantidades, validar viewport e impresión |
| Coste real | Separa consumo y presupuesto; enlace al cálculo de tres cenas | Verificar con ticket real y cantidades efectivamente usadas |

## Cambios realizados

- Tres cenas: tabla de compra resuelta de 10 filas, con importe hipotético de 10,25 € y desglose de precios por envase. No incluye plato principal de la tercera cena, agua, sal, especias ni transporte. Sin promesa de ahorro ni precios reales. Tabla semántica, región desplazable enfocada con teclado, estilos de impresión; falta validación visual real.
- Tickets: ejemplo ficticio que concilia descuento de 0,30 €, dos paquetes de pasta y calabacín, subtotal 3,00 €. El descuento no se atribuye si no puede identificarse su destino.
- Coste real: enlace contextual a la tabla. Quiénes somos: metodología y estado de validación explícitos. Las cuatro fichas que atribuían el texto a un supuesto equipo editorial pasan a identificar la propuesta con el proyecto; no se atribuye experiencia inventada.
- No se añaden páginas de relleno; el inventario se mantiene en 20 páginas y 6+6 fichas. Sin imágenes que se hagan pasar por fotografías propias.

## Prueba de campo por ficha (cuando se disponga de evidencia)

Registrar fecha real, receta y versión, persona que acepta compartir su experiencia (no publicar identidad privada sin permiso), ingredientes pesados, equipo, tiempo activo y total, número de raciones obtenidas, modificaciones respecto a la propuesta, textura/resultado observado, foto original autorizada, errores y ajuste necesario. Si no se cocina una receta, conservar su condición de propuesta sin evidencia física. Para una compra, conservar internamente la fuente autorizada, fecha y formato; publicar únicamente datos necesarios sin recibos ni identificadores personales. No inventar testimonios, autores o descuentos. No es requisito que el sitio tenga una cantidad fija de fichas o fotos para aprobar: estas comprobaciones son criterios propios de calidad.

## Regresión y decisión

scripts/check_editorial_examples.py: 10 filas y cálculos de compra, 16 cantidades cotejadas en recetas, total 10,25 €, ejemplo de ticket y seis avisos de prueba culinaria pendiente. Regresión local: check_portal.py, check_privacy.py, check_recetario.cjs, check_portal_preview.py, check_worker_preview.py y check_portal_http.py correctos. Las siete pruebas son estáticas, simuladas o locales: no demuestran aprobación por Google, renderizado en navegador real, tráfico genuino ni calidad culinaria de primera mano. El control calidad_editorial del gate sigue pendiente. No publicar, no activar anuncios ni reenviar la solicitud.
