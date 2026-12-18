# Changelog

## 0.1.18 (2026-12-18)

- **Approval previews**: page-1 JPEG via `pdftoppm -jpeg` without Pillow; PyMuPDF/pypdfium2 fallbacks; 1 MiB MCP cap; `preview_source` / `preview_detail` on stderr and in `state.json`.
- **No truncating previews**: never slice encoded JPEG/PNG/WebP bytes; step down `scale-to`/DPI/quality and fall back to placeholder when still over 1 MiB. `pdftoppm` runs with a 30s subprocess timeout.

## 0.1.17 (2026-12-04)

- Plugin **0.1.17**: `directory/` MCP-only bundle for Anthropic directory (non-Verified allowlist); marketplace root unchanged; manifest `userConfig` for optional agent API key; icon at `.claude-plugin/icon.png`; removed root `AGENTS.md`.

## 0.1.16 (2026-11-29)

- **Visible stamp placement**: anchor inside CropBox ∩ MediaBox with margin; respect page `/Rotate`; clamp widget rect so the stamp never extends past the page edge (fixes clipped appearance on A4).
- **Stamp text fit**: wrap long Signed-by / Reason values to two lines; serial shows `ABCD … WXYZ` when needed; final guard keeps glyphs inside the appearance box.
- Marketplace/plugin manifests **0.1.16**; bundled skill wheel synced.

## 0.1.13 (2026-11-22)

- **Visible stamp value column**: measure Signed by / Reason / Issuer / Serial text with Adobe Helvetica AFM widths (WinAnsi path); shrink row font down to 70% before truncating with a single ellipsis so long names (e.g. `PERONA REQUENA ALMUDENA`) no longer clip past the plate edge.
- **Plugin directory**: drop bundled Pillow wheels (~7.7 MiB each; over Anthropic's 5 MiB per-file cap). Default PDF stamp still uses pre-baked **`lk-watermark-device-rgb.bin`** (`/LkWm0`) with no Pillow; approval previews fall back to PNG when Pillow is absent; `--stamp-logo` works when the sandbox already has Pillow.
- Plugin/marketplace manifests **0.1.13**, directory URLs, icon, and README aligned for Claude plugin directory submission.

## 0.1.12 (2026-11-18)

- **Root-cause fix for pyHanko default stamps**: `prepare` / `finish` fail closed when the PDF would show pyHanko's `Digitally signed by …` default (`stamp_branding_guard`).
- **`bin/liminal-sign`**: cache key includes bundled wheel **SHA-256** (not version alone); clear errors when offline install fails (no silent fallback).
- **SKILL.md**: forbid hand-written pyHanko signing; require `liminal-sign --version` **0.1.12**; document cache reset.
- **CI**: rebuild check — bundled `skills/liminalkeys-sign/wheels/liminalkeys_sign-*.whl` must match `packages/liminalkeys-sign` source.
- Plugin/marketplace manifests and skill wheel synced to **0.1.12**.

## 0.1.10 (2026-11-15)

- **`prepare --out state.json`**: single step for CMS hash, compressed page-1 preview (WebP when Pillow + `pdftoppm` available), and `sign_hash` payload (`digest_base64`, `previews`, artifact paths).
- **`prepare --cert-chain`**: split a PEM chain file into leaf + intermediates; optional `--pdf` alias.
- **`finish`**: `embed` + mandatory `validate` in one command, driven by `state.json`.
- **`liminal-sign` console alias** matching `liminalkeys-sign`.
- Skill **`bin/liminal-sign`**: installs the bundled wheel into a versioned cache venv once per machine/session (no repeated `pip install` each signing run); falls back to `--target` site-packages when `venv` is unavailable.
- Offline wheels: add **`typing_extensions`** (pyHanko → `aiohttp` dependency) for resolver-free sandbox installs.
- **`bin/liminal-sign`**: always `python3 -m liminalkeys_sign` (no PATH recursion); recursion guard env `LIMINAL_SIGN_IN_RUN_CLI`.
- **Pillow**: cp312 + cp313 manylinux wheels for `--stamp-logo` only; default watermark via **`lk-watermark-device-rgb.bin`** (`/LkWm0` DeviceRGB XObject, no Pillow at runtime).
- **SKILL.md**: fixed minimal MCP/tool flow — one certificate list, one chain fetch, no re-listing, no narration between steps; `sign_hash` retry uses the same `approval_id` / `client_nonce`.
- **Branded visible stamp** (from liminal-keys): neutral plate, LK watermark (`lk-square-mark-cropped.png`), WinAnsi ellipsis, serial grouping, locale/timezone dates, 248×96 default; **visible stamp is prepare default** (`--invisible-signature` to opt out).

## 0.1.9

- Initial packaged skill with invisible-by-default PAdES, approval previews, MCP envelope embed, and validation gate.