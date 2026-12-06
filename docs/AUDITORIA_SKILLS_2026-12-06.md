# Auditoría de las skills adjuntas — 2026-12-06

Alcance: checkout completo de Shalev, con una app Android nativa en Jetpack Compose (`Android/`) y un relay Cloudflare opcional (`relay/`). Esta revisión aplica las siete guías adjuntas a lo que sí existe, corrige las brechas puntuales encontradas y separa explícitamente lo ya cubierto de lo que no corresponde al producto o no se pudo validar en este contenedor.

## Resultado por skill

| Skill | Aplicación / resultado |
|---|---|
| `compose-ui` | Se conserva `:designsystem` como fuente visual (`ShalevTheme`, roles de color, tipografía, espaciado, tamaños y movimiento); las pantallas usan los componentes/tokens Shalev. La navegación consulta `WindowSizeClass` para el layout compacto/adaptativo. Los flujos de pantalla y estado se mantienen en ViewModels y componentes de contenido; las colecciones visibles usan lifecycle-aware collection. En esta revisión se corrigió la única llamada de la app a `collectAsState()` en `RecorridoModulo.kt` por `collectAsStateWithLifecycle(initialValue = true)`, preservando el estado inicial que evita parpadeo. |
| `compose-ux` | Se mantienen navegación Compose de una Activity, barra de navegación de destinos principales, hojas para filtros/contexto, diálogos para decisiones críticas, snackbars/avisos para feedback no crítico y estados explícitos de carga/vacío/error en los flujos probados y capturados. Las acciones destructivas y formularios tienen confirmación/validación donde corresponde. La app conserva su microcopy español y sus reglas operativas (por ejemplo, no vender sin turno abierto). |
| `compose-ix` | La navegación por deslizamiento ya usa reconocimiento horizontal con cancelación, respeta componentes hijos y bordes de gestos del sistema, y limita la acción a destinos raíz. Se endureció el swipe de la isla: ahora el dedo controla el desplazamiento en cada evento; `Animatable` interrumpe y asienta el movimiento, `VelocityTracker` aporta la velocidad, y distancia/velocidad deciden el descarte. Un gesto corto vuelve con spring; la animación se puede detener al comenzar otro toque. Se conserva la acción semántica «Cerrar aviso» y el botón visible de cierre como alternativas al gesto. Se añadieron pruebas unitarias de los dos umbrales. |
| `Notificacion.md` | Android usa el adaptador visual nativo de Shalev en la zona de Snackbar, no una copia web de Dynamic Island ni una notificación del sistema para mensajes in-app. La isla es una píldora que se expande, limita las acciones, agrupa repetidos, pagina la cola y confirma «Limpiar» en dos pasos; éxito/info expiran y error/advertencia/carga persisten. Hay anuncios live region, pausa por interacción, ampliación del tiempo para accesibilidad, tema claro/oscuro y pruebas JVM/Robolectric de semántica, temporizadores, cola, acciones, cierre y anfitriones simultáneos. |
| `design-system.md` | Se aplica el sistema ya establecido en `DESIGN_SYSTEM.md` y `UI_UX_IX.md`, no la plantilla con placeholders de la skill: el proyecto posee una paleta propia contrastada y pruebas (`ContrastTest`), tema oscuro tonal, tokens Compose, iconos propios, motion centralizado, objetivos táctiles y captura visual. En esta revisión también se centralizaron los colores de las exportaciones PNG (tablas, tarjetas e ID de licencia) en `ColorTokens`; el borde se alinea al token accesible `L_OUTLINE`. No se introducen colores, tipografías ni radios web ajenos al producto. |
| `unslop` | Se eliminó un uso no lifecycle-aware de `collectAsState`; se conservaron comentarios que documentan invariantes de seguridad, decisiones del dueño, migraciones y workarounds. No se hizo una eliminación masiva de comentarios ni código sin pruebas de que fueran redundantes o no usados. No hay Vue/Nuxt/Tailwind en el producto. |
| `ipv-pos-inventory` | Aplicación POS/inventario Android offline-capable: Room + SQLCipher local; ventas/movimientos/recepciones por transacciones; stock con movimientos auditables, motivos y registros de revisión; UUID/recibos idempotentes en comandos; sincronización cifrada LAN y relay opcional con límites; múltiples locales de negocio; lotes/caducidad, arqueo de caja, fondo inicial, conteo y diferencias, reportes, reintentos y estados de sincronización. El inventario actual también conserva cantidades proyectadas dentro de la base y no es exclusivamente una suma materializada de todos los movimientos. No se amplió el producto con almacenes/pasillos, variantes/modificadores, órdenes de compra o búsqueda de UPC/EAN: no existen hoy como módulos completos y añadirlos requeriría decisiones de alcance y migración, no un cambio cosmético de skill. La app almacena cuentas/tarjetas bancarias receptoras del comercio, no procesa ni persiste PAN/CVV de clientes; por eso no se declara cumplimiento PCI DSS ni un terminal certificado. Las inspecciones de terminal y cierre de lotes no aplican a la app actual. |

## Depuración realizada

1. **Relay: vulnerabilidad alta en dependencia de desarrollo.** `npm ci` inicial reprodujo tres hallazgos `high` en `miniflare`/`wrangler` a través de `ws@8.21.0` (DoS por agotamiento de memoria ante respuestas pong). Se añadió un override reproducible a `ws@^8.23.1` y se actualizó el lockfile sin renovar indiscriminadamente el árbol de dependencias. Tras una instalación limpia, `npm audit --audit-level=high` informa **0 vulnerabilidades** y todas las pruebas del relay pasan.
2. **Lifecycle Compose.** La única llamada `collectAsState()` localizada en el código de UI se sustituyó por `collectAsStateWithLifecycle`; se mantiene `initialValue = true` para evitar que el recorrido guiado parpadee antes de leer DataStore.
3. **Interacción de swipe.** El asentamiento de la isla se cambió de un desplazamiento con retorno animado sin velocidad heredada a `Animatable` + `VelocityTracker`, con umbral de desplazamiento y de velocidad y regreso con velocidad inicial. Se agregaron pruebas unitarias de umbrales positivo/negativo y una regresión de UI para el arrastre corto que debe regresar sin descartar.
4. **Tokens en exportaciones.** Los colores repetidos en `ImagenTabla`, `Tarjetas` y el PNG del ID de Perfil se reemplazaron por tokens compartidos. `ContrastTest` incorpora comprobaciones de texto, marca y borde de las exportaciones.

## Verificación ejecutada en este checkout

| Comando / comprobación | Resultado |
|---|---|
| `python3 -m unittest discover -s tools/verificacion/tests` | **Pasó: 29 pruebas.** |
| `python3 tools/verificacion/botones.py` | **Pasó: 0 incumplimientos.** |
| `npm ci` en `relay/` | **Pasó** con el lockfile actualizado. |
| `npm test` en `relay/` | **Pasó: 7 pruebas**, incluida integración de runtime Miniflare/WebSocket binario. |
| `npm audit --audit-level=high` en `relay/` | **Pasó: 0 vulnerabilidades.** |
| `./gradlew shalevTests`, `shalevCheck`, compilación Kotlin/Room/Hilt, lint, Roborazzi e instrumentados | **No ejecutados**: este contenedor no tiene `java`, `JAVA_HOME` ni Android SDK/`ANDROID_HOME`. No se presenta una revisión estática como compilación. |
| `python3 tools/verificacion/api_minima.py` | **No ejecutable**: requiere `ANDROID_HOME`. |
| Validación Room/KSP de v21 y `MigrationTestHelper` | **Pendiente**, como ya advierten `AGENTS.md`, `README.md` y `docs/VERIFICACION.md`; esta tarea no declara v21 validada. |
| Pruebas en dispositivos, TalkBack, capturas y flujo entre teléfonos | **Pendientes de dispositivo/emulador**; no se afirman como realizadas. |

## Revalidación requerida con toolchain Android

En un entorno JDK 17 + Android SDK 35, ejecutar desde la raíz:

```bash
./gradlew shalevTests
./gradlew shalevCheck
./gradlew :app:recordRoborazziDebug
./gradlew shalevInstrumentedTests
```

En la revisión de cambios de interfaz, inspeccionar las capturas claro/oscuro y probar TalkBack, tamaño de fuente grande, «Quitar animaciones», pantallas compactas/expandidas y el swipe corto/largo con interrupción durante el retorno. Para el flujo IPV, seguir además las pruebas de dos teléfonos y de transferencias indicadas en `Pruebas.md` y `PRUEBAS_DISPOSITIVO.md`.
