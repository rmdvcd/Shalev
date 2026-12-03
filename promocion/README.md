# Material de promoción

Esta carpeta conserva solo las **capturas originales** que usan el manual y la ficha de la tienda.
Los vídeos, collages y audios se generan bajo demanda y **no se versionan** en git (pesan más de 100 MB
y se reconstruyen con los guiones de `tools/`).

| Archivo | Uso |
|---|---|
| `capturas/` | Pantallas reales de la app (1080×2400, tema claro y oscuro) usadas por `MANUAL_USUARIO.md` |
| `../Android/play_store/capturas/` | Capturas de la ficha de Google Play |
| `campana_social/TEXTOS_PARA_PUBLICAR.md` | Textos listos para copiar en redes y WhatsApp |
| `campana_social/MUSICA.md` | Cortes, derechos y notas de las variantes con música |

## Cómo se regeneran los medios

```powershell
# 1. Sembrar los datos en el teléfono (APK de depuración instalada)
adb shell am start -n cu.shalev.app.debug/cu.shalev.app.seed.SeedActivity

# 2. Capturas nuevas: guardarlas en app_usb_check/shot_*.png (1080x2400)
# 3. Montar los collages
python tools/seed_demo/collage.py

# 4. Campaña social, reel y vídeo promocional
python tools/seed_demo/campana_social.py
python tools/video_promo/generar_promo_90.py
python tools/video_manual/generar_video.py
```

El sembrador vive en `Android/data/src/debug` (no entra en el APK de release) y las fotos de los artículos
están en `tools/seed_demo/seed_fotos` (créditos en `tools/seed_demo/CREDITOS.md`).

Los guiones y la narración siguen siendo la fuente de verdad del contenido: el material publicado (MP4,
MP3, PNG, JPG, SRT e informes JSON) no se conserva en el repositorio, solo se regenera. Los textos de
`campana_social/` y las capturas sí se versionan.
