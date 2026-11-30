# Descubierta automatizada de imágenes con licencia

Este documento describe el pipeline `scripts/find_licensed_product_images.py`, una
herramienta de **investigación** que nunca publica ni promueve imágenes por sí sola.

## Reglas duras

1. **Ninguna imagen de Amazon se publica ni se guarda.** Con
   `--reference-source amazon_memory`, la URL se lee de un snapshot local de
   identidad y la foto se trae a memoria solo para calcular un dHash; se
   descarta al terminar y se omite del reporte. Con `official`, la referencia
   es una imagen del fabricante. En ambos casos la referencia se descarta y
   nunca se envía a un modelo.
2. **No se usa ningún modelo de IA, visión por computadora ni ML.** La comparación
   es un dHash determinista de 64 bits calculado localmente con Pillow.
3. **Solo licencias verificables.** Whitelist: `cc0` y `by`. Se rechazan
   `by-sa`, `by-nc`, licencias sin URL HTTPS y resultados sin autor o sin página
   de origen. El texto de atribución se conserva en el reporte.
4. **El modelo debe coincidir exactamente.** Se exigen todas las expresiones
   `--model-include` y se rechaza cualquiera que coincida con `--model-exclude`.
   Esto evita el fallo real detectado: fotos CC0 del **SE 2** presentadas como si
   fueran del **SE 3**.
5. **Fail-closed.** Sin candidata que pase licencia + modelo + dimensiones, el
   resultado es `BLOCKED: NO_LICENSED_MATCH`. Si pasa esos filtros pero el dHash
   difiere, el estado es `REVIEW_REQUIRED` y la imagen sigue en staging. Nada
   entra a `assets/` automáticamente.
6. **Aprobación humana obligatoria.** Tanto `ACCEPTED` como `REVIEW` siguen en
   staging. Solo el operador puede autorizar su promoción, con limpieza de
   metadata y registro en `media_rights`.

## Proveedores

Se consultan dos proveedores con metadatos de licencia verificables:
[Openverse](https://api.openverse.org/) (agrega Commons, Flickr y otros) y la
API directa de [Wikimedia Commons](https://commons.wikimedia.org/w/api.php).
Commons se consulta con `--provider commons` o `--provider both`; se admiten
consultas adicionales con `--query-alt`. Las licencias se normalizan desde
`extmetadata`: solo `cc0` y `by` pasan; `by-sa`, `by-nc`, `by-nd` y las
desconocidas se rechazan. Todas las peticiones usan
`User-Agent: Agent/vettedgearlab-affiliate-engine`, con reintento acotado y
throttling para no disparar límites de tasa.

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

Para usar la foto de Amazon **solo como referencia en memoria**:

```powershell
python scripts/find_licensed_product_images.py `
  --asin B0HJ9ZNRKT `
  --query "Apple Watch SE" `
  --model-include "se\s*3" --model-include "40\s*mm" `
  --model-exclude "se\s*2|series\s*\d|ultra" `
  --reference-source amazon_memory `
  --identity-snapshot data/evidence_snapshots/asin-B0HJ9ZNRKT-identity.html `
  --report data/image_candidates/B0HJ9ZNRKT/report-amazon.json
```

La URL se extrae del snapshot local de identidad; la imagen se descarga a
memoria, se hashea con dHash y se descarta. El reporte omite la URL
(`url_omitted_from_report: true`).

Opciones útiles: `--no-download` (solo metadatos), `--max-distance` (umbral de
dHash, por defecto 12 de 64 bits), `--page-size`, `--stage-dir`.

## Lote completo del catálogo

`scripts/batch_find_product_images.py` aplica el pipeline a los 20 ASIN de
`data/catalog.json` contra **ambos proveedores**. Las reglas de consulta,
consultas alternativas y modelo exacto viven en `data/image_search_rules.json`;
las consultas son amplias y los regex hacen el filtrado. Si falta un snapshot
de identidad, se captura el HTML público de `camelcamelcamel.com/product/<ASIN>`
con el User-Agent obligatorio. Solo se guarda texto: nunca bytes de imagen de
Amazon.

```powershell
python scripts/batch_find_product_images.py
```

El resumen se escribe en `data/image_candidates/summary.json` (gitignored).

Resultado de la ejecución ampliada del 2026-11-29: 20 ASIN procesados, 0 errores
fatales, 0 imágenes promovidas y **4 candidatas en `REVIEW_REQUIRED`**: tres para
NOCO GB40 (una CC BY 2.0 del producto, una copia en Commons y una de pinzas de
batería que menciona el modelo) y una para eero Pro 7 (CC0, `Eero Pro 7 Internet
Router.jpg`). El resto quedó `BLOCKED`. Todas tienen licencia y modelo filtrados,
pero la distancia dHash exige revisión humana antes de cualquier promoción.

## Salida

El reporte JSON contiene `status`, `reason`, `providers`, `queries`,
`endpoints`, `search_errors` (si los hay), cada candidata con su decisión y
motivos, `accepted`, `review`, y las banderas `amazon_reference_in_memory`,
`amazon_images_stored: false`, `amazon_images_published: false`,
`model_used: false`, `reference.stored: false`. Los estados son
`CANDIDATES_FOUND`, `REVIEW_REQUIRED` y `BLOCKED`.

Los archivos descargados quedan en `data/image_candidates/<ASIN>/`, que está
en `.gitignore`. No se versionan binarios.

## Límites

- El dHash es una **señal débil**: mide similitud global de la imagen, no
  identidad del producto. Una distancia alta tampoco prueba que sea otro
  producto; por eso esas candidatas se marcan `REVIEW`, no se descartan.
  Ninguna distancia sustituye la revisión humana.
- CC BY exige atribución visible en la página; CC BY-SA está excluido por sus
  obligaciones de licencia derivada.
- Una licencia "usuable" no implica que la foto represente al ASIN. El filtro de
  modelo es la única defensa automática y puede necesitar ajuste por producto.
- Este pipeline no crea páginas, media briefs ni registros de producto.
