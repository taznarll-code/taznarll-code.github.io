# Respaldo y recuperación — 2026-12-29
## Alcance y evidencia
Ensayo aislado del portal público candidato, con 40 archivos conocidos y sus hashes Git blob cotejados con el commit inmutable 5bfcd5db18c7823a4ddf9d4e8cb5b3265090ae03 mediante lectura de GitHub. Todos coincidieron. El manifiesto registra estos archivos, no acredita que sea todo el árbol ni todo el historial del repositorio. No incluye aplicación autenticada, datos de usuarios, Stripe, Supabase, Cloudflare, secretos ni archivos no listados.
Se probó el cifrado autenticado AES-256-GCM (nonce aleatorio de 96 bits, sal aleatoria, derivación Scrypt) mediante la biblioteca cryptography 50.0.0. No se desarrolló un cifrador propio. El formato MCIPORTAL01 es específico de este script. La contraseña debe ser fuerte y guardarse fuera del repositorio; el mínimo de longitud no garantiza entropía.
Resultados:
- 40 archivos restaurados byte por byte en directorio temporal nuevo.
- Cinco suites de regresión desde la copia restaurada: portal, privacidad, preview, HTTP (32 casos), filtro de recetas (17 aserciones).
- Ocho pruebas negativas: contraseña incorrecta, manipulación del cifrado, truncado, sobrescritura de archivo, sobrescritura de directorio, destino dentro de Git, manifiesto distinto y fuente alterada. Todas rechazadas.
- Cifrado con sal/nonce distintos en una segunda operación y archivo de respaldo con permisos 0600 en el entorno Unix probado.
- La clave aleatoria de prueba y la copia temporal no se conservan. No es un respaldo operativo permanente ni un simulacro de restauración de producción. No se da por superado backup_restaurado.
- No se desactivó la validación TLS: git ls-remote directo falló por certificado de cadena no confiable; se usó el conector de GitHub para validar los 40 blobs.

## Repetición
El manifiesto es una fotografía del commit indicado; no usar la cabeza de la rama si algún archivo ha cambiado. Obtener ese commit mediante un cliente Git autorizado con TLS válido, o reconstruir los archivos desde el conector verificando todos los hashes. Conservar una copia del manifiesto y del programa de recuperación por separado. Ejemplo desde la rama que contiene la herramienta:
```sh
git worktree add --detach /ruta/privada/mci-fuente 5bfcd5db18c7823a4ddf9d4e8cb5b3265090ae03
python3 scripts/check_portal_backup.py --source /ruta/privada/mci-fuente
python3 scripts/portal_backup.py --root /ruta/privada/mci-fuente create /ruta/privada/respaldo.mci
python3 scripts/portal_backup.py --root /ruta/privada/mci-fuente restore /ruta/privada/respaldo.mci /ruta/privada/restaurado-nuevo
```
Requiere Python 3.12 y cryptography (versión comprobada 50.0.0), Node para pruebas del recetario. No introducir contraseñas en chat, argumentos, Git ni registros. El script pide contraseña sin eco en terminal. Crear y restaurar solo en carpetas privadas nuevas y fuera de ambos árboles fuente; usar entorno de confianza y un gestor de contraseñas. La restauración nunca hace push, despliegue ni escritura de base de datos. Una interrupción de disco puede dejar una salida incompleta; no reutilizarla sin inspección. Verificar de nuevo integridad antes de utilizarla.

## Respaldo definitivo y criterio de salida
1. Identificar referencia actualmente desplegada, configuración de publicación y hash; no asumir que main coincide con producción.
2. Obtener copia completa del repositorio y su historial relevante, revisar metadatos de despliegue y dependencias y establecer inventario de activos de cada servicio.
3. Preparar copia cifrada de la versión realmente desplegada y, por separado, del candidato definitivo. El titular decide custodia de claves y ubicación de dos copias independientes. No almacenar credenciales en Git.
4. Si el alcance cambia a la app, plan independiente de fuente, configuración, DB/Storage de Supabase y Stripe; restaurar solo a entorno aislado con permisos y sin acceso a pagos reales.
5. Restaurar desde la copia definitiva autenticada, verificar hashes, ejecutar pruebas y registrar tiempos. Validar también la recuperación de configuración de alojamiento y un procedimiento de reversión.
6. Solo entonces actualizar el gate de respaldo y, con autorización, considerar publicación. El gate de AdSense permanece bloqueado; ninguna modificación de producción realizada.

Referencia técnica: https://cryptography.io/en/stable/hazmat/primitives/aead/
