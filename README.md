# Shalev

Aplicación Android nativa de punto de venta e inventario. Este repositorio contiene únicamente el código fuente, los recursos de la aplicación y las pruebas automatizadas necesarias para compilarla y verificarla.

## Requisitos

- JDK 17.
- Android SDK con `platforms/android-35` y `build-tools/35.0.0`.
- La ruta del SDK debe estar en `ANDROID_HOME` o en `Android/local.properties` (`sdk.dir=...`); este último archivo es local y no se versiona.

## Compilar

Desde la raíz del repositorio:

```bash
./gradlew :app:assembleDebug
```

En Windows:

```bat
gradlew.bat :app:assembleDebug
```

El APK de depuración se genera en `Android/app/build/outputs/apk/debug/`.

También puede invocarse Gradle desde `Android/` con `./gradlew`.

## Pruebas y comprobaciones

```bash
./gradlew shalevTests       # pruebas JVM
./gradlew :app:lintDebug    # lint de la aplicación
./gradlew shalevCheck       # pruebas, lint, APK debug y permisos
```

Las pruebas de instrumentación requieren un emulador o dispositivo:

```bash
./gradlew shalevInstrumentedTests
```

## Módulos

- `Android/app`: aplicación, pantallas y navegación.
- `Android/core`: utilidades compartidas.
- `Android/domain`: modelos y casos de uso.
- `Android/data`: persistencia, respaldos y exportaciones.
- `Android/designsystem`: tema y componentes visuales.
- `Android/licencia`: cliente y verificación de licencias.

Consulta `LICENSE_CLIENT.md` para las condiciones de licencia del cliente.