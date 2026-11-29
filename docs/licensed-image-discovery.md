# Descubierta automatizada de imágenes con licencia

Este documento describe el pipeline `scripts/find_licensed_product_images.py`, una
herramienta de **investigación** que nunca publica ni promueve imágenes por sí sola.

## Reglas duras

1. **No se usa ninguna imagen de Amazon.** No se descarga, no se guarda, no se
  hashea y no se envía a ningún modelo. La referencia visual es una imagen
   oficial del fabricante, traída a memoria y descartada al terminar.
2. **No se usa ningún modelo de IA, visión por computadora ni ML.** La comparación
   es un dHash determinista de 64 bits calculado localmente con Pillow.
3. **Solo licencias verificables.** Whitelist: `cc0` y `by`. Se rechazan
   `by-sa`, `by-nc`, licencias sin URL HTTPS y resultados sin autor o sin página
   de origen. El texto de atribución se conserva en el reporte.
4. **El modelo debe coincidir exactamente.** Se exigen todas las expresiones
   `--model-include` y se rechaza cualquiera que coincida con `--model-exclude`.
   Esto evita el fallo real detectado: fotos CC0 del **SE 2** presentadas como si
   fueran del **SE 3**.
5. **Fail-closed.** Sin candidata que pase licencia + modelo + dimensiones +
   similitud, el resultado es `BLOCKED: NO_LICENSED_MATCH`. Nada entra a `assets/`.
6. **Aprobación humana obligatoria.** Una candidata `ACCEPTED` sigue en staging.
   Solo el operador puede autorizar su promoción, con limpieza de metadata y
   registro en `media_rights`.

## Proveedor

Se consulta la API pública de [Openverse](https://api.openverse.org/), que
agrega Wikimedia Commons, Flickr y otros repositorios con metadatos de licencia.
Todas las peticiones usan `User-Agent: Agent/vettedgearlab-affiliate-engine`.

## Uso

```powershell
python scripts/find_licensed_product_images.py `
  --asin B0HJ9ZNRKT `
  --query "Apple Watch SE" `
  --model-include "se\s*3" `
  --model-include "40\s*mm" `
  --model-exclude "se\s*2|series\s*\d|ultra" `
  --reference-url "https://www.apple.com/v/apple-watch-se-3/d/images/overview/welcome/hero__fnvi3x49ydei_large.jpg" `
  --report data/image_candidates/B0HJ9ZNRKT/report.json
```

Opciones útiles: `--no-download` (solo metadatos), `--max-distance` (umbral de
dHash, por defecto 12 de 64 bits), `--page-size`, `--stage-dir`.

## Salida

El reporte JSON contiene `status`, `reason`, cada candidata con su decisión y
motivos, `accepted`, y las banderas `amazon_images_used: false`,
`model_used: false`, `reference.stored: false`.

Los archivos descargados quedan en `data/image_candidates/<ASIN>/`, que está
en `.gitignore`. No se versionan binarios.

## Límites

- El dHash es una **señal débil**: mide similitud global de la imagen, no
  identidad del producto. Una distancia baja no sustituye la revisión humana.
- CC BY exige atribución visible en la página; CC BY-SA está excluido por sus
  obligaciones de licencia derivada.
- Una licencia "usuable" no implica que la foto represente al ASIN. El filtro de
  modelo es la única defensa automática y puede necesitar ajuste por producto.
- Este pipeline no crea páginas, media briefs ni registros de producto.
