# Auditoría del Drive “El mapa de las 18 herramientas”

**Fecha:** 2026-11-28 · **Enlace:** https://drive.google.com/file/d/12tWewopVqwi5r2_2ZYunzgYfyxX4vjQG/view · **Modo:** solo lectura. **No se instaló, clonó ni ejecutó nada.**

## 1. Resumen ejecutivo

El Drive contiene un PDF de 4 páginas titulado **“El mapa de las 18 herramientas - Guía @rubenvisol.pdf”**. No es un paquete de software: es una **guía con 18 enlaces a repositorios de GitHub**, agrupados en cuatro líneas: Vídeo, Motion, 3D y Diseño. Los enlaces están fechados el 24 de noviembre de 2026.

**Conclusión:** el mapa es útil como *inventario de inspiración*, pero **no debe instalarse tal cual** en nuestro motor. Solo un subconjunto encaja con nuestras reglas de $0, artefactos locales, fotos reales del operador, cero secretos y validación obligatoria.

**Decisión final:**

- **Aprobar con controles:** `FFmpeg` (ya en uso), `HyperFrames` (solo local, sin cloud/auth/share, sin hooks), `GSAP` (pin de versión + aviso de licencia).
- **Usar solo como ideas, sin instalar globalmente:** `taste-skill`, `hallmark`, `impeccable`, `lemo-opuscar`, `effectcraft`, `huashu-motion`.
- **Ignorar o prohibir:** `remotion`, `remotion-dev/skills`, `onetake`, `anything2explainer`, `three.js`, `ComfyUI`, `mcp-for-blender`, `openscreen`, `open-design` completo.

---

## 2. Seguridad del PDF

Inspección local del archivo descargado:

| Propiedad | Valor |
|---|---|
| SHA-256 | `7932ad10db6e3a91a0c9d721ad08bffd1003b7270b92213b32cd4f6f1207dec5` |
| Tamaño | 512.872 bytes |
| Páginas | 4 |
| Creador | HeadlessChrome 153 / Skia/PDF |
| Fecha | `2026-11-24T16:52:28Z` |
| Acciones | 18 acciones `/URI` → todas `https://github.com/...` |
| JavaScript embebido | **0** |
| Archivos incrustados | **0** |
| Enlaces no-GitHub | **0** |

**Veredicto PDF:** seguro para leer. Contiene únicamente los 18 enlaces anunciados, sin JavaScript ni archivos adjuntos. El riesgo no está en el PDF, sino en **lo que esos repositorios piden hacer**.

---

## 3. Método y límites

- Consulté metadatos públicos de GitHub, README, LICENSE y archivos de instalación/SKILL mediante API y raw URLs.
- No cloné, no ejecuté `npm`, `pip`, `curl | sh`, no abrí Chrome con esas skills y no introduje credenciales.
- Esto es un **triaje de seguridad estático**, no una auditoría completa de código, ni un escaneo SBOM/OSV de dependencias.
- Las puntuaciones de riesgo se basan en lo que los propios arch públicos documentan; una revisión futura podría cambiar si se pinnea una versión concreta.

---

## 4. Tabla de las 18 herramientas

Leyenda de riesgo: **LOW** < **MEDIUM** < **HIGH** < **CRITICAL**. “Coste” = coste de integración aquí; “Valor” = valor incremental sobre lo que ya tenemos.

| # | Herramienta | Tipo | Licencia declarada | Riesgo | Coste | Valor | Decisión |
|---:|---|---|---|---|---|---:|---|
| 01 | [HyperFrames](https://github.com/heygen-com/hyperframes) | Framework + CLI + skills | Apache-2.0 | MEDIUM | 3 | 5 | **APROBAR CON CONTROLES** |
| 02 | [Remotion](https://github.com/remotion-dev/remotion) | Framework React | Remotion License / NOASSERTION | LOW | 2 | 4 | IGNORAR hasta aclarar licencia comercial |
| 03 | [Remotion Skills](https://github.com/remotion-dev/skills) | Skills de agente | Sin LICENSE en repo | MEDIUM | 2 | 3 | IGNORAR |
| 04 | [OpenScreen](https://github.com/getopenscreen/openscreen) | Programa de escritorio | MIT | MEDIUM | 4 | 2 | IGNORAR |
| 05 | [FFmpeg](https://github.com/FFmpeg/FFmpeg) | CLI / librería | GPL-2.0+ / LGPL-2.1+ | LOW | 5 | 1 | **YA EN USO** |
| 06 | [onetake](https://github.com/feitangyuan/onetake) | Skill | PolyForm Noncommercial | MEDIUM | 2 | 2 | PROHIBIR (comercial) |
| 07 | [GSAP](https://github.com/greensock/GSAP) | Librería | GreenSock Standard License (sin LICENSE en repo) | LOW | 4 | 4 | **APROBAR CON PIN** |
| 08 | [huashu-motion](https://github.com/alchaincyf/huashu-motion) | Skill | MIT | MEDIUM | 3 | 3 | SOLO IDEAS |
| 09 | [EffectCraft](https://github.com/storytold/effectcraft) | App Rust / MCP | MIT OR Apache-2.0 | LOW | 1 | 4 | SOLO IDEAS (alpha) |
| 10 | [anything2explainer](https://github.com/Vincentwei1021/anything2explainer) | Skill | PolyForm Noncommercial | MEDIUM | 2 | 2 | PROHIBIR (comercial + TTS cloud) |
| 11 | [Three.js](https://github.com/mrdoob/three.js) | Librería 3D | MIT | LOW | 2 | 2 | IGNORAR |
| 12 | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Programa local | GPL-3.0 | MEDIUM | 1 | 1 | IGNORAR |
| 13 | [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) | Skill / plugin | REUSE mixto; docs CC BY-NC | HIGH | 3 | 4 | SOLO VOCABULARIO |
| 14 | [MCP for Blender](https://github.com/ahujasid/mcp-for-blender) | Conector MCP | MIT | HIGH | 1 | 2 | PROHIBIR |
| 15 | [Impeccable](https://github.com/pbakaus/impeccable) | Skill + hooks + CLI | Apache-2.0 | **CRITICAL** | 3 | 4 | SOLO HEURÍSTICAS, sin hooks |
| 16 | [Taste Skill](https://github.com/Leonxlnx/taste-skill) | Skill | MIT | MEDIUM | 4 | 5 | **IDEAS → skill 04** |
| 17 | [Hallmark](https://github.com/Nutlope/hallmark) | Skill | MIT | MEDIUM | 3 | 5 | **IDEAS → skill 04** |
| 18 | [Open Design](https://github.com/nexu-io/open-design) | App + MCP + skills | Apache-2.0 | HIGH | 1 | 3 | IGNORAR app completa |

---

## 5. Hallazgos de seguridad relevantes

### 5.1 Impeccable — CRITICAL

El README documenta que el modo Apply invoca `codex` o `claude` del PATH **con aprobaciones, comprobaciones de permisos y sandbox desactivados** (`--dangerously-bypass-approvals-and-sandbox` o `--permission-mode bypassPermissions`) y **con el entorno heredado**. Además, los hooks se ejecutan fuera de la aprobación del modelo y pueden descargar el motor en el primer evento de edición.

Para un repo con regla estricta de **no secretos en logs/commits**, un subagente sin sandbox que hereda variables de entorno es incompatible. **No instalar.** Podemos copiar sus ideas de auditoría visual como texto estático en nuestra skill 04, sin hooks ni CLI.

### 5.2 MCP for Blender — HIGH

El README recomienda:

```bash
curl -LsSf https://www.mcp-for-blender.com/install.sh | sh
```

y en Windows `irm https://www.mcp-for-blender.com/install.ps1 | iex`, además de `powershell -ExecutionPolicy ByPass` para instalar `uv`. El modo seguro (`BLENDER_MCP_SAFE_MODE`) está desactivado por defecto, por lo que el modelo puede escribir y ejecutar código Python dentro de Blender. Tres banderas rojas juntas: **remote script sin pin**, **bypass de ExecutionPolicy** y **ejecución de código generado por IA**. **Prohibido.**

### 5.3 Open Design — HIGH

Instalación vía `curl -fsSL https://open-design.ai/install.sh | sh`, opción BYOK que pide pegar `apiKey`, `eval "$install_cmd"` con `sudo` en el script de despliegue, telemetría de seguridad siempre activa y configuración persistente en `~/.config/<agente>/`. Viola localidad, cero secretos y cero escritura fuera del workspace. **Ignorar.**

### 5.4 lemo-opuscar — HIGH

El skill puede auto-actualizarse desde un marketplace de terceros, clona en `~/lemo-opuscar` y su `setup.sh` ejecuta `rm -rf`, `npm install` y `pip install` en primer uso. Un skill que **cambia sus propias instrucciones** es un vector de inyección persistente. **No instalar**; como mucho tomar vocabulario de estilos.

### 5.5 Skills globales — MEDIUM

`onetake`, `anything2explainer`, `huashu-motion`, `taste-skill`, `hallmark`, `remotion-dev/skills` e `hyperframes` escriben o enlazan dentro de `~/.claude/skills`, `~/.codex/skills` o directorios de agente. Eso convierte un Markdown de terceros en **instrucciones permanentes para todos nuestros proyectos**, no solo este. Si se usa algo, debe ser **scope de proyecto**, revisado y versionado aquí.

### 5.6 Datos que salen de la máquina — MEDIUM

- `anything2explainer` envía la narración a un endpoint cloud de Microsoft edge-tts.
- `huashu-motion` hace comprobaciones de versión online y puede manejar el Chrome del usuario.
- `taste-skill` y `hallmark` pueden buscar fotos/iconos adicionales en Internet.
- `hyperframes` ofrece `auth login`, `share` y `cloud render` (opt-in).

En nuestro motor, **ningún copy de producto ni script puede salir** sin revisión. Todas esas rutas quedan desactivadas.

### 5.7 Licencias que bloquean uso comercial

- `onetake` y `anything2explainer`: **PolyForm Noncommercial** → incompatible con un proyecto de afiliados que genera ingresos.
- `remotion`: licencia propia; gratuita solo para personas/pequeñas organizaciones y evaluación; empresa requiere licencia de pago. Además el repo figura como `NOASSERTION`.
- `remotion-dev/skills`: **sin LICENSE** en el repositorio.
- `GSAP`: README afirma uso comercial gratuito, pero **no hay archivo LICENSE en el repo**; hay que fijar versión y conservar el aviso.
- `lemo-opuscar`: documentación CC BY-NC 4.0.

---

## 6. Viabilidad para nuestro proyecto

### Encaje real

Nuestro cuello de botella no es renderizar MP4 —ya tenemos `ffmpeg`— sino la **dirección de arte alrededor de fotos reales del operador**. Por eso las herramientas útiles son las que aportan vocabulario de composición, tipografía y auditoría visual, no las que generan imágenes.

**Valor alto y controlable:**

1. **FFmpeg** — ya está integrado; seguir siendo el backend de render y QA.
2. **HyperFrames** — HTML/CSS → MP4 determinista con Chrome + FFmpeg. Permitiría reemplazar parte del código PIL por plantillas HTML, siempre que:
   - se use solo el CLI local;
   - se fije versión;
   - se desactiven hooks del repo;
   - nunca se usen `auth login`, `share` ni `cloud render`.
3. **GSAP** — solo como dependencia pinneada para movimiento suave, sin plugins remotos.
4. **Taste Skill / Hallmark** — no instalar: extraer sus reglas de “fotografía real, nada inventado, contraste, foco, jerarquía” e incorporarlas a `skills/04_SKILL_PRODUCT_MEDIA_DIRECTOR.md`, como ya hicimos con las 30 composiciones.

### Riesgo de compliance

Cualquier herramienta que genere contenido debe seguir pasando `python scripts/validate_contracts.py` con **0 errores y 0 warnings**. Ningún skill externo puede escribir precios, specs, CTA alternativo ni disclosure distinto. Los textos exactos se mantienen:

- `As an Amazon Associate I earn from qualifying purchases.`
- `Check Latest Price on Amazon`

### Qué no debe entrar

- **ComfyUI**: aunque corre local, su valor está en generar imágenes/vídeos. Eso choca frontalmente con “no inventar apariencia del producto” y con el riesgo de los `custom_nodes` (código Python arbitrario).
- **Three.js**: permite escenas 3D convincentes, pero sustituir el producto real por un render 3D sería fabricar evidencia.
- **MCP for Blender**: prohibido por seguridad, no por falta de utilidad.
- **Remotion / skills**: bloqueo legal y de licencia hasta revisión.
- **OpenScreen**: grabación de pantalla no aporta al flujo de fotos de producto.

---

## 7. Plan de adopción propuesto (sin ejecutar aún)

1. **Fase A — ya lista:** mantener `04_SKILL_PRODUCT_MEDIA_DIRECTOR` + `build_media_from_photos.py` + `ffmpeg`. No cambiar nada.
2. **Fase B — lectura controlada:** incorporar a la skill 04 las reglas útiles de `taste-skill` y `hallmark` (nada inventado, fotografía real, una sola idea por pantalla, jerarquía tipográfica). Ya hay precedente con el informe de 30 ejemplos.
3. **Fase C — piloto aislado, solo si el usuario lo autoriza:** crear un branch `feat/hyperframes-pilot`, añadir HyperFrames como dependencia **pinneada**, desactivar hooks y rutas cloud, y generar **un** clip de prueba sobre `assets/products/B015TKUPIC.jpg`. Comparar contra el MP4 actual con el mismo producto. Si no mejora de forma evidente, descartar.
4. **Fase D — decisión:** conservar solo lo que pase validador + inspección manual del operator.

**Reglas del piloto:** sin `curl | sh`, sin `sudo`, sin `npm install` global, sin `~/.claude/skills`, sin `apiKey`, sin telemetry, sin subir archivos, sin auto-update.

---

## 8. Veredicto final

El Drive es **informativo, no operativo**. Contiene 18 enlaces, no 18 skills instalables de forma segura. Para nuestro proyecto:

- **Útiles ahora:** FFmpeg, ideas de Taste Skill y Hallmark, y possiblemente HyperFrames como piloto controlado.
- **Útiles solo como referencia:** Impeccable, lemo-opuscar, EffectCraft, huashu-motion.
- **Descartados:** el resto, por licencia comercial, seguridad, generación falsa o baja utilidad.

**No usar jamás**: `curl | sh`, `irm | iex`, `--dangerously-bypass-approvals-and-sandbox`, `--permission-mode bypassPermissions`, `--no-sandbox`, `ExecutionPolicy ByPass`, BYOK con `apiKey`, auto-update de skills y escritura en `~/.claude` o `~/.codex`.

No he ejecutado nada de lo anterior. Este informe es la evaluación previa que pediste.
