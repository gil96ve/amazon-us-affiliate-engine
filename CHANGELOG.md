# Changelog

Todas las mejoras se registran aquí. Formato semántico: `feat(skill): ...` / `fix(skill): ...` / `chore(skill): ...`.

## [Unreleased]

- `docs(research)`: completed the 20-ASIN photo-rights deep dive. The committed English shortlist at `docs/research/catalog-photo-rights-deep-dive.md` reports 0 rights-cleared images, 7 review-required candidates, 9 manufacturer-permission-needed, 3 press-kit/human-review and 1 blocked ASIN. Full evidence stays in gitignored `data/deep_photo_research/`. No image was promoted or published.
- `docs(research)`: retried the two exact-model CC0 iPad candidates using the exact required `User-Agent`; one downloaded with dHash 30 > 12 and the other returned 404. The shortlist now records the verified distance. No image was promoted.
- `feat(research)`: switched to a 20-ASIN photo-rights investigation because no operator sample is available. Added `scripts/summarize_deep_photo_research.py` to combine four gitignored worker reports into `docs/research/catalog-photo-rights-deep-dive.md` and `data/deep_photo_research/combined.json`. Nothing is promoted or published.
- `docs(research)`: detailed explanation of the operator-owned-photo path in `docs/research/operator-photo-path.md` — $0/lower-risk rationale, residual risks, exact hero/detail photo brief for `B0DWRYJWKG`, rights declaration, local pipeline commands and what remains blocked.
- `docs(research)`: added a ready-to-send, NOT-sent WOLFBOX image-permission request at `docs/research/wolfbox-image-permission-request.md` with exact image/video URLs, proposed credit wording and the evidence checklist for a future reply. Added power-cut recovery instructions to `docs/HANDOFF_NEXT_SESSION.md`.
- `docs(research)`: answered whether a disclaimer/source credit authorises WOLFBOX photos. No: captured Terms of Service require express written permission; the affiliate disclosure is a separate FTC obligation. Documented four compliant paths (written permission, affiliate/creator program assets, operator photo, CC0/CC BY fallback) in `docs/research/wolfbox-megavolt24air-deep-dive.md`. Stored byte snapshots and SHA-256 of the WOLFBOX Terms, Affiliate Program and Content Creator Program pages. Media remains `REVIEW_ONLY`.
- `feat(research)`: deep-dive dossier for catalog product n.º 2 (`B0DWRYJWKG`, WOLFBOX MegaVolt 24Air) covering the official product page/JSON, help-center manual index, four manufacturer guides, 11 product images and the intro video. Stored official media in gitignored research staging with hashes and EXIF-stripped previews; no page, evidence pack, claim approval or promotion. Flagged a blocked 10L diesel vs 6L diesel spec conflict. Documented in `docs/research/wolfbox-megavolt24air-deep-dive.md`.
- `feat(media)`: `scripts/collect_manufacturer_media.py` stages manufacturer-owned media for local human review only, with exact URLs, SHA-256, dimensions, EXIF detection and clean PNG previews. Rights remain `MANUFACTURER_COPYRIGHT_NOT_LICENSED`; nothing is publishable or promoted.
- `fix(research)`: `scripts/capture_evidence_snapshot.py` retries transient 403/429/5xx with bounded backoff while keeping the exact required `User-Agent: Agent/vettedgearlab-affiliate-engine`.

- `feat(media)`: pipeline fail-closed `scripts/find_licensed_product_images.py` con Openverse y Wikimedia Commons directo, whitelist de licencias, consultas alternativas, reintento/throttling, filtro de modelo exacto y dHash determinista; la referencia puede ser del fabricante o una foto de Amazon traída solo a memoria, sin guardarla, publicarla ni enviarla a un modelo. Documentado en `docs/licensed-image-discovery.md`.
- `feat(media)`: corredor `scripts/batch_find_product_images.py` y reglas `data/image_search_rules.json` para los 20 ASIN del catálogo contra ambos proveedores. Captura 18 snapshots de identidad de terceros, procesa los 20 ASIN, 0 errores fatales, 0 promociones y 4 candidatas en `REVIEW_REQUIRED` (3 NOCO GB40, 1 eero Pro 7 CC0); el resto `BLOCKED`.
- `feat(research)`: aprobación del operador registrada en las 10 claims de `B0HJ9ZNRKT`; gate en `PASS` para ambos ASIN.
- `feat(research)`: evidence pack `data/evidence_packs/B0HJ9ZNRKT.json` con 10 claims de `apple.com/apple-watch-se-3/specs/`, identidad de ASIN separada (modelo MJKR4LW/A) y aprobación pendiente. No se creó contenido.
- `fix(validator)`: cada claim debe incluir `snapshot_sha256` y el gate recalcula el hash de su snapshot; `asin_identity` se valida por separado y nunca se usa como fuente de claims.
- `fix(validator)`: `manufacturer_docs` aceptado como fuente verificable en benefits, junto a `user` y `amazon_page`.
- `feat(research)`: aprobación del operador registrada en el pack de NOCO; gate en `PASS` y página `docs/p/noco-boost-gb40.html` regenerada con claims verificadas del fabricante, sin precios y con disclosure junto al CTA.
- `feat(research)`: ruta alternativa `manufacturer_docs` para cuando no se cumplen las 10 ventas calificadas; `scripts/capture_evidence_snapshot.py` guarda el contenido exacto y el gate verifica el SHA-256 de cada snapshot.
- `feat(research)`: primer evidence pack `data/evidence_packs/B015TKUPIC.json` con 8 claims verificadas en `no.co/gb40` y `no.co/gb40/specs`. El gate pasa toda la evidencia y solo bloquea por `OPERATOR_APPROVAL_PENDING`.
- `docs(api)`: requisitos reales de Creators API verificados en la documentación oficial: cuenta Associates aceptada, ≥10 ventas calificadas en 30 días, titular principal y aprobación final; se corrige el enlace 404 de la guía. La API no es pública ni gratuita.
- `feat(research)`: estrategia research-first en `docs/research-first-strategy.md` con jerarquía de fuentes, evidence packs, frescura y fail-closed. El gate `scripts/validate_research_evidence.py` bloquea cualquier creación sin evidencia verificada.
- `feat(skill)`: skill 00 v1.2.0 convierte el research gate en preflight obligatorio antes de skills 01–05; sin pack válido emite `BLOCKED` y no crea nada.
- `fix(compliance)`: el disclosure exacto se coloca dentro de la sección `#cta` antes del enlace en las 11 páginas; el validador rechaza disclosure ausente, tardío o fuera de la sección.
- `fix(api)`: el conector Creators API es ahora data-only: no descarga ni cachea imágenes, solicita solo `itemInfo.title`, marca expiración de 24 h y envía `User-Agent: Agent/vettedgearlab-affiliate-engine`.
- `docs(api)`: `docs/creators-api-image-intake.md` queda deprecated; lo sustituye `docs/creators-api-data-intake.md` con las reglas de abril 2026.
- `docs(policy)`: política de Tienda actualizada con los hallazgos de las Program Policies del 14 abril 2026 y las FTC Endorsement Guides; email/SMS solicitados permitidos, no solicitados prohibidos.
- `docs(compliance)`: auditoría completa de Creator University en `docs/creator-university-audit.md` con matriz de permitido, condicionado y prohibido, basada en 34 páginas oficiales.
- `fix(validator)`: el manifiesto de Tienda registra duración, audio, voz, productos etiquetados y resolución de cada video; ningún clip puede pasar a `ready` sin ≥30 s, voz, sin música y ≤10 ASIN etiquetados que aparezcan.
- `feat(skill)`: skill 00 v1.1.0 incorpora la sección de cumplimiento Creator University, la prohibición de enviar datos de Amazon a IA y las reglas de Creator Ads.
- `docs(policy)`: la política de Tienda cubre fotos, listas, collages, videos, Creator Ads, IA y tráfico; el portal público enlaza la auditoría.

- `fix(api)`: PA-API 5 está deprecado; el conector `scripts/fetch_paapi_images.py` ahora usa Amazon Creators API (OAuth `client_credentials`, endpoint `/catalog/v1/getItems`) y declara `source_rights: creators_api`. El valor `pa_api` sigue aceptado por compatibilidad.
- `fix(media)`: el conector ya no crea briefs incompletos; solo actualiza registros existentes y deja que la skill 04 construya el brief completo.
- `docs(api)`: guía segura `docs/creators-api-image-intake.md` con credenciales fuera del repo, enlaces oficiales de registro y flujo dry-run → piloto → completo.
- `feat(store)`: política `docs/amazon-influencer-store-content-policy.md`, manifiesto `data/influencer_store_manifest.json` y scripts `build_influencer_store_manifest.py` / `add_store_disclosures.py`. Todo contenido de Tienda exige ASIN, imagen ≥105 px en formato permitido y declaración `sponsored` + `AI-generated` cuando aplica.
- `fix(validator)`: valida las 11 páginas de producto, el manifiesto de Tienda y los requisitos de disclosure sponsored/AI-generated; `under-desk-cable-tray` queda bloqueado por `NO_AMAZON_PRODUCT_ASIN`.
- `fix(media)`: `image-2.png` usa `fit_contain` sobre el crop unión producto+accesorios; ya no se cortan pinzas, cable, funda ni guía. Nueva revisión local: confianza 10/10, "all included accessories".
- `feat(skill)`: nueva skill `05_SKILL_RUNWAY_PRODUCT_DIRECTOR` (v1.0.0) para hero centrado, producto con accesorios y clip runway 2.5D desde foto real con derechos declarados.
- `feat(media)`: `scripts/build_runway_media.py` + `scripts/probe_photo_bbox.py`; `image-1.png`, `image-2.png` y `clip-3.mp4` regenerados para NOCO GB40 con CTA/disclosure exactos y metadata limpia.
- `docs(research)`: decisión de derechos de fotos de internet y resultado del gate de sentimiento en `docs/research/runway-rights-decision.md` + `data/runway_rights_assessment.json`.
- `feat(review)`: `scripts/review_creative_sentiment.py` acepta `--clip` para revisar una pieza específica; resultado final del clip runway: PASS advisory, índice 6.17, sin flags duros.
- `feat(review)`: `scripts/review_runway_stills.py` confirma producto centrado/dominante en `image-1.png`, accesorios visibles en `image-2.png` y textos de compliance exactos (confianza 10/10).
- `fix(skill)`: skill 00 incorpora la etapa 05 y el KPI 5 al chain y al schema de salida.
- `fix(skill)`: v1.1.0 - nueva skill `04_SKILL_PRODUCT_MEDIA_DIRECTOR` con dirección de arte, fail-closed por derechos de imagen y KPI 4.
- `fix(skill)`: renderer de fotos reales reescrito: producto dominante, scrim inferior localizado, zoom controlado y metadata saneada.
- `feat(skill)`: contrato `data/media_briefs.json` validado por `scripts/validate_contracts.py`.
- `docs(research)`: 30 composiciones publicitarias analizadas y comparadas en `docs/research/product-photo-composition-30.md` + `data/media_reference_library.json`.
- `fix(skill)`: la skill 04 incorpora los tres patrones canónicos resultantes de la investigacion.
- `docs(research)`: auditoria de seguridad y viabilidad de las 18 herramientas del Drive en `docs/research/drive18-tool-audit.md` + `data/drive18_tool_audit.json`.
- `feat(media)`: `scripts/review_creative_sentiment.py`, review local advisory de sentimiento con Ollama, contact sheets y umbrales PASS/REGENERATE.
- `chore(skill)`: skill 04 v1.1.0 incorpora el review de sentimiento como extension del KPI 4; skill 00 lo refleja en el handoff final.
- `docs(research)`: resultados del review local en `docs/research/local-sentiment-review.md`; 10 revisados, 1 PASS, 9 REGENERATE con triaje humano pendiente.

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
