# Plan de pruebas para ejecutar en el PC real

**Propósito:** entregar este documento a otra IA en el PC de desarrollo para que ejecute las comprobaciones pendientes de Android y del relay, registre aquí mismo resultados reproducibles y no confunda una revisión estática con una prueba ejecutada. Después de completar las secciones de resultados, devolver este archivo para analizar los hallazgos.

**Estado inicial:** las comprobaciones Python y del relay ya pasaron en el entorno de Arena. En ese entorno no hay Java/JDK ni Android SDK, así que siguen pendientes la compilación y las pruebas Android. La última auditoría está en [`docs/AUDITORIA_SKILLS_2026-12-06.md`](docs/AUDITORIA_SKILLS_2026-12-06.md); el historial de verificación, en [`docs/VERIFICACION.md`](docs/VERIFICACION.md).

## Instrucciones para la IA que ejecuta las pruebas

1. Trabaja sobre el checkout y la rama actuales; **no cambies de rama, no hagas `reset`, `clean`, `checkout` de archivos modificados, commit ni push**.
2. Antes de empezar, registra la rama, el commit, el estado del árbol y el entorno en «Identificación de la corrida». Este árbol contiene cambios sin commit: verifica que estás probando los mismos cambios que se describen en la auditoría. Si no están presentes, detente y anota la diferencia; no reconstruyas ni inventes cambios.
3. Usa un emulador o teléfono **de pruebas**, sin datos reales del negocio. No instales un APK debug encima de producción, no desinstales producción y no uses el keystore de release. No copies a este archivo datos personales, CI, licencias, claves, QR, tokens ni credenciales.
4. Ejecuta las fases en orden. Registra cada resultado como **PASS**, **FAIL**, **BLOCKED** (no fue posible), **SKIPPED** (se decidió no ejecutar) o **FLAKY** (resultado no estable). Pega el comando, código de salida, conteo si aparece y el fragmento pertinente del error; no marques PASS solo porque la tarea arrancó.
5. No aceptes ni regeneres automáticamente `Android/data/schemas/**`, las capturas doradas ni `lint-baseline.xml`. Si cambian, conserva el diff y documenta qué tarea lo produjo; la persona responsable decidirá si se versiona.
6. No arregles código en esta corrida. Si descubres un defecto, registra pasos de reproducción, resultado esperado/observado y evidencia. Así podremos analizar primero el resultado y separar fallos de producto, entorno y test.

## 1. Identificación de la corrida — completar antes de ejecutar

| Dato | Resultado de esta corrida |
|---|---|
| Fecha y hora (incluye zona horaria) | Pendiente |
| IA/operador que ejecuta | Pendiente |
| PC: sistema operativo y versión | Pendiente |
| Rama (`git branch --show-current`) | Pendiente |
| HEAD (`git rev-parse HEAD`) | Pendiente |
| `git status --short` inicial | Pendiente |
| ¿Están presentes los cambios de la auditoría del 2026-12-06? (sí/no; describir discrepancias) | Pendiente |
| JDK (`java -version`, `./gradlew --version`) | Pendiente |
| Android SDK: ruta, plataformas instaladas, `compileSdk` disponible | Pendiente |
| Emulador/teléfono: modelo, API, ABI, resolución/densidad | Pendiente |
| `adb devices` (sin identificadores sensibles) | Pendiente |
| RAM libre / espacio libre si hubo fallos de recursos | Pendiente |

Comandos de identificación (desde la raíz del repositorio; no muestran secretos):

```bash
git branch --show-current
git rev-parse HEAD
git status --short
git diff --stat
java -version
./gradlew --version
adb devices
```

Si `java`, JDK 17, SDK 35 o el dispositivo no están disponibles, no improvises una instalación sobre la app de producción: marca las pruebas afectadas como BLOCKED y explica por qué.

## 2. Pruebas automatizadas Android

Ejecutar desde la raíz. Deja que Gradle termine por completo y conserva la salida de error/los XML; no hace falta pegar logs enteros si son enormes.

### 2.1 Suite JVM completa

```bash
./gradlew shalevTests --console=plain
```

Incluye las pruebas de los módulos `core`, `licencia`, `domain`, `data`, `designsystem` y `app`, sin emulador. Registrar conteos por módulo si Gradle los muestra, cantidad total ejecutada/fallida/omitida, duración y primer fallo con su causa completa.

### 2.2 Regresiones del cambio reciente

La suite completa anterior debe incluir estos casos. Ejecutarlos además de forma aislada para que un fallo quede identificado sin ambigüedad:

```bash
./gradlew :designsystem:testDebugUnitTest \
  --tests cu.shalev.designsystem.AvisosGestoTest \
  --tests cu.shalev.designsystem.ContrastTest \
  --console=plain

./gradlew :app:testDebugUnitTest \
  --tests cu.shalev.app.avisos.AvisosIslaUiTest \
  --console=plain
```

Criterios: umbrales de descarte por desplazamiento/velocidad a ambos lados; arrastre corto retorna sin descartar; isla de avisos y temporizadores conservan sus regresiones; tokens raster pasan contraste. Si un filtro `--tests` no encuentra una clase, registra el error exacto y no lo cuentes como test aprobado.

### 2.3 Room/KSP y versión de esquema 21

```bash
./gradlew :data:kspDebugKotlin --console=plain
git status --short -- Android/data/schemas
git diff -- Android/data/schemas/cu.shalev.data.db.ShalevDatabase/21.json
```

- Confirma que Room/KSP termina sin errores y genera el esquema desde las entidades vigentes.
- No edites el JSON a mano ni descartes un diff generado. Si `21.json` cambia, anota qué entidades/índices/defaults cambiaron y deja el diff para revisión.
- Si el comando no existe en esa instalación de Gradle, anota `./gradlew :data:tasks --all` con el nombre de la tarea KSP equivalente; no marques la generación PASS por aproximación.

Con emulador o teléfono de pruebas conectado, verifica de manera específica la migración 20→21:

```bash
./gradlew :data:connectedDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=cu.shalev.data.EsquemaTest \
  --console=plain
```

Debe pasar `EsquemaTest.migracion20a21ConservaLosEmpleadosYAnadeLaSolicitudDeImportacion` y el resto de la clase; confirma también que la prueba abre el esquema actual de Room. Registra fallos de KSP, hash de identidad, columnas/defaults, fixtures o `MigrationTestHelper` por separado.

### 2.4 Compilación y puerta de verificación

```bash
./gradlew :data:compileDebugAndroidTestKotlin :app:compileDebugAndroidTestKotlin --console=plain
./gradlew shalevCheck --console=plain
```

`shalevCheck` incluye suite JVM, `lintDebug`, `assembleDebug` y comprobación de permisos fusionados. Registra por separado cada tarea que falle. Un fallo por descarga de dependencias, JDK, memoria, permisos del SDK o caché es un fallo de entorno, no un defecto funcional demostrado; aporta la causa concreta y no lo reclasifiques como PASS.

### 2.5 Instrumentados completos

Solo con un emulador API 34+ o dispositivo conectado y autorizado:

```bash
./gradlew shalevInstrumentedTests --console=plain
```

Equivale a los instrumentados conectados de `:data` y `:app`. Registra dispositivo/API, suites, tests ejecutados/fallidos/ignorados y rutas de informes HTML/XML. Si falla un test, repítelo una vez aislado solo para diagnosticar; conserva ambos resultados y no ocultes el primer fallo.

## 3. Capturas, API mínima y checks de accesibilidad

### 3.1 Comparación visual

```bash
./gradlew :app:verifyRoborazziDebug --console=plain
```

Revisa el informe/diff claro y oscuro. **No ejecutes `recordRoborazziDebug` ni actualices PNG dorados automáticamente**. Si `verify` indica diferencias, registra el nombre de cada captura, ruta del diff y si parece cambio real o ruido ambiental/fuente. Las capturas no sustituyen la revisión manual.

### 3.2 API mínima

Después de que `:app:assembleDebug` haya terminado:

```bash
python3 tools/verificacion/api_minima.py
```

Registra clases revisadas, llamadas no permitidas y código de salida. Si la herramienta no encuentra SDK/APK, marca BLOCKED y anota la salida exacta.

### 3.3 Accessibility Test Framework

Con un emulador API 34 o posterior:

```bash
./gradlew :app:connectedDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=cu.shalev.app.AccessibilityTest \
  --console=plain
```

Registra si `enableAccessibilityChecks()` encuentra áreas táctiles pequeñas, contraste, descripciones o semántica incorrecta. Esta suite no funciona como sustituto con Robolectric; debe correrse instrumentada.

## 4. Relay Cloudflare (Node 22+)

En una terminal, cambia solo el directorio de trabajo a `relay/`. `npm ci` recrea `node_modules` del relay a partir de su lockfile; no modifica el código de la app.

```bash
cd relay
node --version
npm ci
npm test
npm audit --audit-level=high
WRANGLER_SEND_METRICS=false npx wrangler deploy --dry-run
```

Criterios: Node 22; siete pruebas de `node --test` u otro conteo explicado por la versión del checkout; auditoría sin vulnerabilidades altas; dry-run empaqueta Worker y bindings sin desplegar. No ejecutes `wrangler deploy`, login ni despliegues reales.

## 5. Revisión manual segura en dispositivo/emulador

Usa una instalación debug aislada y datos ficticios. Documenta capturas sin datos personales; no publiques Logcat con datos del negocio.

| Caso | Pasos y resultado esperado |
|---|---|
| Aviso: gesto corto | Mostrar un aviso persistente; iniciar un arrastre horizontal inferior al umbral y soltar. Debe volver al origen, no descartarlo ni quedarse desplazado. |
| Aviso: umbral/velocidad | Arrastrar más allá del umbral y, por separado, probar un flick rápido. Debe seguir el dedo y descartar solo al alcanzar uno de los umbrales configurados. |
| Interrupción | Durante el retorno animado, tocar/arrastrar de nuevo. La interacción nueva debe tomar prioridad sin saltos ni cierre involuntario. |
| Alternativa accesible | Abrir la tarjeta y cerrar con el botón visible; con TalkBack, localizar la acción «Cerrar aviso». El swipe no puede ser la única forma de descartar. |
| Accesibilidad visual/movimiento | Repetir claro/oscuro, TalkBack, tamaño de letra grande y «Quitar animaciones». Registrar cualquier solapamiento, anuncio duplicado, timeout imposible o animación que impida tocar. |
| Exportaciones raster | Generar desde datos ficticios una imagen de tabla/inventario, tarjeta de producto e imagen del ID solo si se puede usar una licencia de prueba segura. Verificar que exportan, que el contenido no cambia y que marca/texto/borde son legibles. No guardar ni pegar el ID/CI/QR real en este documento. |
| Ciclo de vida del recorrido | Abrir un recorrido, enviar la app al fondo y volver. No debe parpadear antes de leer DataStore ni cambiar el estado «visto» por la colección lifecycle-aware. |
| POS básico | En una base descartable, abrir/cerrar turno de prueba, registrar una venta ficticia y comprobar que aparece una sola vez en registros, sin modificar datos de producción. |

Anota para cada caso: dispositivo/API, pasos exactos, resultado esperado, resultado observado, reproducibilidad (n de intentos) y evidencia local (ruta, no adjuntar archivos sensibles).

Las pruebas entre dos teléfonos de venta/sincronización descritas en [`PRUEBAS_DISPOSITIVO.md`](PRUEBAS_DISPOSITIVO.md) solo son necesarias si la IA observa regresiones en sincronización o si se decide ampliar la auditoría funcional. Esta tanda no cambió el protocolo ni la base de negocio; no arriesgues datos de producción para repetir esas pruebas.

## 6. Resultados — completar después de ejecutar

### 6.1 Resumen

| Fase | Estado (PASS/FAIL/BLOCKED/SKIPPED/FLAKY) | Conteo / evidencia | Comentario |
|---|---|---|---|
| Preparación/toolchain | Pendiente | — | — |
| `shalevTests` | Pendiente | — | — |
| Regresiones aisladas (Gesto/Contraste/Avisos) | Pendiente | — | — |
| KSP + esquema v21 | Pendiente | — | — |
| `EsquemaTest` (20→21) | Pendiente | — | — |
| Compilación de androidTest + `shalevCheck` | Pendiente | — | — |
| `shalevInstrumentedTests` | Pendiente | — | — |
| `verifyRoborazziDebug` | Pendiente | — | — |
| API mínima 26 | Pendiente | — | — |
| `AccessibilityTest` en API 34+ | Pendiente | — | — |
| Relay: tests/audit/dry-run | Pendiente | — | — |
| Pruebas manuales | Pendiente | — | — |

### 6.2 Registro por comando

Copia este bloque una vez por cada comando ejecutado (incluidos los fallidos):

```text
ID de prueba:
Fecha/hora y zona:
Comando exacto (desde qué directorio):
Código de salida:
Estado: PASS / FAIL / BLOCKED / SKIPPED / FLAKY
Duración:
Resultado resumido (tests ejecutados/fallidos/omitidos o tareas):
Primer error completo y causa (si aplica):
Ruta del informe/log local:
¿Cambió algún archivo del repositorio? (lista y motivo):
Notas:
```

### 6.3 Defectos encontrados

Por cada defecto, añade una entrada separada; no combines fallos distintos:

```text
ID:
Severidad: bloqueante / alta / media / baja / informativa
Área: build / test / Room / UI / accesibilidad / exportación / relay / entorno
Dispositivo/API (si aplica):
Pasos mínimos para reproducir:
Esperado:
Observado:
Frecuencia (reproducciones/intentos):
Evidencia local no sensible:
¿Parece producto, test, dependencia o entorno? ¿Por qué?
```

### 6.4 Cambios al terminar

| Comprobación | Resultado final |
|---|---|
| `git status --short` posterior | Pendiente |
| Diff inesperado o generado (schemas, capturas, lint baseline) | Pendiente |
| Archivos de informes nuevos y ubicación | Pendiente |
| Pruebas no ejecutadas y motivo | Pendiente |
| Recomendación de la IA (sin modificar código): listo para análisis / necesita diagnóstico / bloqueado | Pendiente |

## 7. Entrega para análisis posterior

Cuando termines, deja completadas las tablas anteriores en este mismo archivo. Indica cualquier discrepancia con la rama/commit inicial y conserva los logs/informes en el PC. No hace falta copiar salidas completas de miles de líneas: pega los resúmenes, errores relevantes y rutas locales. No edites `docs/VERIFICACION.md` ni cambies baselines durante la corrida; primero entregaré este archivo para analizar resultados y decidir qué registrar oficialmente.
