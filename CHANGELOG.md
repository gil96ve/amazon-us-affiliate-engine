# Changelog

Todas las mejoras se registran aquí. Formato semántico: `feat(skill): ...` / `fix(skill): ...` / `chore(skill): ...`.

## [Unreleased]

- `fix(skill)`: v1.1.0 — nueva skill `04_SKILL_PRODUCT_MEDIA_DIRECTOR` con dirección de arte, fail-closed por derechos de imagen y KPI 4.
- `fix(skill)`: renderer de fotos reales reescrito: producto dominante, scrim inferior localizado, zoom controlado y metadata saneada.
- `feat(skill)`: contrato `data/media_briefs.json` validado por `scripts/validate_contracts.py`.
- `docs(research)`: 30 composiciones publicitarias analizadas y comparadas en `docs/research/product-photo-composition-30.md` + `data/media_reference_library.json`.
- `fix(skill)`: la skill 04 incorpora los tres patrones canónicos resultantes de la investigacion.
- `docs(research)`: auditoria de seguridad y viabilidad de las 18 herramientas del Drive en `docs/research/drive18-tool-audit.md` + `data/drive18_tool_audit.json`.
- `feat(media)`: `scripts/review_creative_sentiment.py`, review local advisory de sentimiento con Ollama, contact sheets y umbrales PASS/REGENERATE.
- `chore(skill)`: skill 04 v1.1.0 incorpora el review de sentimiento como extension del KPI 4; skill 00 lo refleja en el handoff final.
- `feat(media)`: gate local de sentimiento visual con Ollama `qwen3.5:4b` en `scripts/review_creative_sentiment.py`, informe en `docs/research/local-video-sentiment-decision.md` y resultados en `data/creative_sentiment_reviews.json`.
- `docs(skill)`: skill 04 incorpora el gate de sentimiento visual como etapa advisory posterior al render.

- `feat(skill)`: lote 01 generado para 3 ASIN con guion, prompts y páginas de producto.
- `feat(skill)`: assets multimedia locales (PNG + MP4) derivados de los prompts verificados, sin fotografías ni precios inventados.
- `fix(skill)`: las páginas por producto pasan a `docs/p/<slug>.html` para que GitHub Pages (/docs) realmente las sirva.
- `feat(skill)`: lote 02 generado para 3 ASIN (power bank, mesh router, micrófonos PartyBox) con PNG + MP4 locales.
- `feat(skill)`: lote 03 generado para 3 ASIN (floodlight cam, compresor silencioso, teclado 61 teclas) con PNG + MP4 locales.
- `feat(skill)`: pipeline opcional para componer PNG + MP4 desde fotos reales aportadas por el operador, sin scraping de Amazon.
- `feat(skill)`: saneado automático de EXIF/XMP/ICC en las fotos aportadas y script independiente `scripts/strip_metadata.py`.

## [v1.0.0] - 2026-11-26

### Bootstrap (Fases 1–6)
- Inicialización de arquitectura base del monorepo y memoria de estado.
- `feat(skill)`: 4 skills con 9 bloques blindados (Directora INTERACTIVE + 3 workers HEADLESS).
- `feat(skill)`: contratos versionados con `run_id`, `input_sha256` y `producer` para evitar pérdida de contexto entre workers.
- `feat(skill)`: fail-closed ante datos no verificables (`BLOCKED: MISSING_FIELD`), sin invención de specs.
- `feat(skill)`: `scripts/validate_contracts.py` (linter de contratos + compliance Amazon Associates).
- `feat(skill)`: `.githooks/pre-commit` con escaneo de secretos (valores nunca impresos).
- `feat(skill)`: `scripts/init_repo.sh` y `scripts/init_repo.ps1` para bootstrap en un paso + Pages desde `/docs`.
- `feat(skill)`: `scripts/self_upgrade.sh` (`GIT_SELF_UPGRADE`) con bump semver, CHANGELOG y PR en rama `skill/auto-*`.
- `feat(skill)`: `tests/run_cold_tests.py` con 4 pruebas adversariales (happy, degradado/offline, estrés, inyección).
- `chore(skill)`: landing demo autocontenida en `docs/index.html` con disclosure y CTA dinámico.
- Configuración preservada: Associate Tag `vettedgearlab-20`, marketplace US, `allow_static_prices=false`.
