# Proyecto Android

Raíz del proyecto Gradle de Shalev. Requiere JDK 17 y Android SDK 35.

```bash
./gradlew :app:assembleDebug   # APK debug
./gradlew shalevTests          # pruebas JVM
./gradlew :app:lintDebug       # lint
./gradlew shalevCheck          # verificación completa sin dispositivo
```

El wrapper de conveniencia `../gradlew` permite ejecutar los mismos comandos desde la raíz del repositorio. La configuración de versiones está en `gradle/libs.versions.toml` y los módulos incluidos, en `settings.gradle.kts`.