# La vía de la foto propia del operador — explicación detallada

**Estado:** documento interno de decisión. No autoriza publicar nada por sí solo.
**Idioma:** es-ES (documentación interna; los artefactos publicados siguen en en-US).

## 1. Qué significa exactamente

"Foto propia del operador" es una fotografía **tomada por ti** con tu cámara/teléfono de una unidad real que tienes. No es:

- una captura de la ficha de Amazon;
- una imagen descargada de `wolfbox.com`, `no.co`, un blog, stock o redes;
- una imagen generada por IA;
- una captura de pantalla de un listado, reseña o manual.

El punto jurídico es simple: quien toma la foto es el autor de esa fotografía y posee su copyright. Por eso el pipeline la declara como `operator_owned`. No necesitamos una licencia de terceros porque el titular del derecho eres tú.

Esto **no** convierte en tuyo el producto ni sus especificaciones. WOLFBOX sigue siendo dueño de la marca y del diseño; nosotros solo tenemos derechos sobre **nuestra fotografía**. Por eso el nombre de la marca puede aparecer en la foto del objeto real, pero no añadimos logos, badges ni texto de marketing inventado.

## 2. Por qué es la vía `$0`

| Concepto | Foto propia | Imagen del fabricante | Creators API |
| --- | --- | --- | --- |
| Coste de licencia | `$0` | Requiere permiso escrito | Requiere cuenta elegible |
| Dependencia de permiso externo | No | Sí | No, pero sí de credenciales |
| Requisito de 10 ventas en 30 días | No | No | **Sí**, hoy bloqueado |
| Atribución obligatoria | No | Sí, si se concede permiso | Según licencia de Program Content |
| Fecha de caducidad / revocación | No | Posible | La licencia puede terminar |
| Riesgo de usar Program Content de Amazon | Ninguno | Ninguno | Alto si se incumple el contrato |
| Procesamiento | Local | Local, pero rights inciertos | Local, pero datos restringidos |

En resumen: no hay que pagar stock, no hay que esperar respuesta de WOLFBOX, no hay que enviar correos, no hay que activar credenciales de API y no hay obligación de crédito. El coste es solo tu tiempo tomando la foto.

## 3. Por qué es de menor riesgo, pero no de riesgo cero

### Lo que resuelve

- **Cadena de título corta:** el único autor eres tú. No hay que rastrear licencias ni autores intermedios.
- **No contradice los Terms de WOLFBOX:** no estamos reproduciendo sus imágenes ni haciendo derivados de sus archivos.
- **No usa Program Content de Amazon:** no entran en juego las reglas de la API ni el IP License.
- **No envía datos de Amazon a ningún modelo:** el único archivo que se procesa es tu foto.
- **No inventa apariencia:** los píxeles son del producto real.
- **Metadata controlada:** el pipeline reconstruye la imagen en RGB y guarda PNG sin `EXIF`, `XMP` ni `ICC`; el evidence pack registra `metadata_stripped: true`.
- **Sin precio estático:** el render solo incluye el CTA exacto `Check Latest Price on Amazon` y la divulgación exacta.

### Lo que NO resuelve

- **No valida especificaciones.** El conflicto `10L diesel` vs `6L diesel` sigue bloqueado. Una foto no demuestra la cilindrada; eso necesita manual o ficha verificada.
- **No sustituye el research gate.** Sigue haciendo falta un `data/evidence_packs/B0DWRYJWKG.json` aprobado antes de crear página, producto o media.
- **No autoriza publicar video en redes.** `social-publish` sigue sin uso y requiere permiso explícito.
- **No elimina el riesgo de objetos terceros dentro de la foto.** Si en el fondo aparece otro producto con marca, un póster, una pantalla con texto o una persona, hay que revisarlo.

### Riesgos residuales y mitigación

| Riesgo | Mitigación |
| --- | --- |
| La foto fue descargada de internet y se declaró como propia | Guarda el original, su hash y una nota de origen; no mintas en `source_rights`. |
| Personas reconocibles en la foto | Usa solo tu propia mano o persona con consentimiento. |
| GPS/fecha/serial en EXIF | El pipeline limpia metadata; conserva el original fuera del repo si quieres auditoría. |
| Color del producto alterado por filtros | No aplicar filtros que cambien el acabado real; luz natural suave. |
| Otros objetos de marca en el encuadre | Fondo neutro; recorta solo sobre píxeles de tu foto. |
| Sugerir propiedades falsas con effects | El video es 2.5D sobre píxeles reales, no un modelo 3D inventado. |

## 4. Qué foto pedir para `B0DWRYJWKG`

No necesitas estudio ni presupuesto. Con un teléfono moderno basta.

### Plano 1 — hero

- Unidad completa, centrada, sin recortar bordes.
- Fondo neutro y original; **no** sustituir fondo.
- Luz suave, sin flash directo ni sombras duras.
- Sin etiquetas de precio, recibos, capturas ni texto de marketplace en cuadro.
- Que se lean las marcas/grabados reales del equipo, sin añadir nada.

### Plano 2 — detalle / accesorios

- Unidad + cables, pinzas, boquillas, bolsa y manual, todos dentro del encuadre.
- Si quieres dar escala, usa **tu propia mano**, nunca una mano recortada de otra imagen.
- Cuidado con el error ya detectado en NOCO: `fit_cover` recortaba accesorios. Preferir `fit_contain` con padding.

### Opcional — turntable

- 6–8 ángulos alrededor del objeto, misma luz.
- Solo si más adelante se quiere un modelo 3D/photogrammetry real.
- Sin turntable, el pipeline disponible es 2.5D: movimiento de cámara, escala, rotación ligera, sombra y luz sobre la foto real. Es lo que se hizo con `clip-3.mp4`.

Guarda los archivos localmente, por ejemplo:

```text
assets/products/B0DWRYJWKG.jpg
assets/products/B0DWRYJWKG-2.jpg
```

## 5. Cómo entra al pipeline del repo

1. **Declarar derechos** en `data/media_briefs.json`, con un registro nuevo para el ASIN:

```json
{
  "asin": "B0DWRYJWKG",
  "slug": "wolfbox-megavolt-24air",
  "source_rights": "operator_owned",
  "source_photo": "assets/products/B0DWRYJWKG.jpg",
  "art_direction": {
    "style": "real_product_photo",
    "dominant_subject": "product",
    "background": "operator_photo_original",
    "scrim": "localized_bottom_only"
  },
  "negative_prompts": [
    "no invented product or fake hands",
    "no baked-in marketplace text or price tags",
    "no stock-photo background replacement"
  ],
  "metadata_policy": {
    "strip_exif": true,
    "strip_xmp": true,
    "strip_icc": true
  }
}
```

`validate_contracts.py` exige que `source_rights` sea uno de `operator_owned`, `licensed`, `pa_api` o `creators_api`. `build_runway_media.py` bloquea con `MISSING_RIGHTS_DECLARATION` si no existe esa declaración.

2. **Sondeo de encuadre opcional**, solo sobre tu foto y en localhost:

```sh
python scripts/probe_photo_bbox.py --source assets/products/B0DWRYJWKG.jpg --output data/manufacturer_media/B0DWRYJWKG/bbox-probe.json
```

Usa Ollama local `qwen3.5:4b` para proponer bounding boxes normalizados. No sube nada, no usa datos de Amazon y sus números son **advisory**: tú confirmas las coordenadas antes de renderizar.

3. **Componer media localmente**:

```sh
python scripts/build_media_from_photos.py
```

Busca `assets/products/<ASIN>.jpg` o `<slug>.jpg`, y usa `-2.jpg` si existe. Compone PNG/MP4 con el hook verificado, el CTA exacto y la divulgación exacta.

Para el tratamiento runway 2.5D con cajas explícitas:

```sh
python scripts/build_runway_media.py \
  --asin B0DWRYJWKG \
  --slug wolfbox-megavolt-24air \
  --source assets/products/B0DWRYJWKG.jpg \
  --product-bbox X1,Y1,X2,Y2 \
  --combo-bbox X1,Y1,X2,Y2 \
  --out-dir docs/media/wolfbox-megavolt-24air \
  --brief-out data/runway_brief_wolfbox.json
```

4. **Registrar derechos** en el evidence pack:

```json
{
  "path": "assets/products/B0DWRYJWKG.jpg",
  "rights": "operator_owned",
  "permission_path": null,
  "metadata_stripped": true,
  "role": "source_photo"
}
```

Y entradas equivalentes para cada derivado. `permission_path` puede ser `null` para `operator_owned`; solo es obligatorio cuando `rights` es `written_permission`.

5. **Verificación obligatoria**:

```sh
python scripts/validate_research_evidence.py --all
python scripts/validate_contracts.py
python tests/run_cold_tests.py
```

6. **Revisión humana antes de promover.** Igual que con NOCO: el still review y el sentiment review son advisory. Tú tienes la última palabra. Nada se sube a redes sin permiso explícito.

## 6. Estado actual para WOLFBOX

No existe todavía `assets/products/B0DWRYJWKG.jpg`, ni registro en `data/media_briefs.json`, ni evidence pack, ni página. Las imágenes del fabricante siguen en `data/manufacturer_media/B0DWRYJWKG/` con estado `REVIEW_ONLY`.

El siguiente paso bloqueante es que tomes las fotos. Cuando estén en disco, puedo declararlas, generar los borradores locales y pasar los gates sin tocar ninguna imagen de WOLFBOX ni de Amazon.
