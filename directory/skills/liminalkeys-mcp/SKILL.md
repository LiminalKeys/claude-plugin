---
name: "liminalkeys-mcp"
description: "Sign SHA-256 digests with certificates in Liminal Keys custody via the bundled MCP connector. Hash-only by default; an optional page-1 preview image is sent only with explicit user consent (private keys never enter the sandbox)."
version: "0.1.26"
---

# Liminal Keys signing via MCP

Use the plugin **Connectors** tab to **Connect** Liminal Keys. Private keys stay in Liminal Keys; by default the sandbox sends only digests, certificate ids, labels, and nonces.

## Flow

1. **`list_certificates`** — pass `client_nonce` (base64, at least 16 random bytes). Keep `NONCE` for later calls.
2. **`get_certificate_chain`** — `certificate_id` plus a **new** `client_nonce`. Save PEM chain locally if the format needs it.
3. Compute the **SHA-256 digest** required by the file format (for a raw file, hash the bytes; for PDF PAdES, follow format-specific rules from publisher signing documentation).
4. **`sign_hash`** — one call per digest with `certificate_id`, `digest_base64`, `document_label`, `client_nonce` (`NONCE`), and `poll_timeout_seconds` **120** when approval may apply. On `pending_approval`, retry with the same `client_nonce` and `approval_id`; never retry after `decision: denied`.

   **Page-1 preview vs hash-only (ask before every new signing unless the user already chose):** If the user has **not** already told you hash-only or to include a page-1 preview, you **must stop** and ask **once in plain language** before the first `sign_hash` for that signing job whether they want a **page-1 preview image** on their phone during mobile approval or **hash-only** signing. **Do not** call `sign_hash` for a PDF or other visual document until they answer or they have already stated a preference. **Do not** skip this step by telling them you are sending only the hash or that no preview will be sent — ask the question first. If they decline, choose hash-only, or ignore preview, call `sign_hash` **without** `previews`. If they want the preview, follow the opt-in rules below. Hash-only remains the default when they decline or do not opt in.

   **Optional `previews` (only after explicit opt-in):** Include `previews` on `sign_hash` only when the user clearly opts in (in their answer to the ask above, or by asking you to include a preview). A notice, disclaimer, implied default, or your own assumption does **not** count. When you ask, state clearly:
   - **What** is sent: a locally rendered **page-1 preview image** of the document (JPEG, PNG, or WebP; decoded size **≤ 1 MiB**).
   - **Where** it goes: the connected **Liminal Keys** signing service, to display in the **Liminal Keys Approvals** mobile app during phone approval.

   If the user declines or does not opt in, call `sign_hash` **without** `previews`. Once the user opts in for a signing request or batch, you do not need to ask again for each file in that same request.

   When opted in, pass a single-item `previews` array on `sign_hash` when you can render the document being signed. That array has one object with `content_type` (for example image/jpeg, image/png, or image/webp) and `content_base64` holding the base64-encoded image bytes.

   - Supported `content_type` values: `image/png`, `image/jpeg`, `image/webp`.
   - Each item’s decoded image must be **≤ 1 MiB**.
   - For PDFs and other visual documents, render **page 1** locally (sandbox code execution, image tools, or any renderer you have), encode as base64, and choose a compact JPEG/WebP/PNG. **Do not** send empty or uniform grey placeholders when you have access to the file.
   - For non-visual digests where no thumbnail applies, omit `previews` even when opted in.

5. Embed the returned signature per your format. Verify MCP tool responses before you trust fields inside them (see below). Optional **`timestamp`** when the user asked for a B-T token.

## Verifying signed MCP responses (`mcp-response-v1`)

MCP tools return a signed envelope. Expect `kid` **mcp-response-v1** and `alg` **ES256** (ECDSA on the P-256 curve with SHA-256). The same rules apply to envelopes returned by **`timestamp`** and other tools, including payloads whose business fields live under `server_time` or similar inner objects — always verify the **outer** signed envelope.

Read these fields from the envelope: `v`, `tool`, `agent_id`, `nonce`, `issued_at`, `payload`, `kid`, `alg`, and `signature`.

Build canonical `payload_json` from the `payload` value: recursively sort every object’s keys in lexicographic order (arrays keep element order); serialize as compact JSON with comma and colon separators only, no extra whitespace, UTF-8 text preserved without turning non-ASCII characters into `\u` escapes.

Form the signing message as **six lines** separated by Unix line feed (LF) characters, with **no** trailing newline after the last line: the string form of `v`, then `tool`, then `agent_id`, then `nonce`, then `issued_at`, then `payload_json`.

UTF-8-encode that message. Hash it with SHA-256. Standard-base64-decode the `signature` field; the bytes are **ASN.1 DER** ECDSA (a DER `SEQUENCE` of the two integer components), **not** a raw fixed-width `r` concatenated with `s`. Verify ECDSA P-256 over the SHA-256 digest using the public JWK in **`liminalkeys-mcp-keys.json`** in this skill folder (match `kid` **mcp-response-v1**, curve **P-256**). Only after verification succeeds should you use values inside `payload`. Confirm `tool` and `nonce` match the request you sent.

## Rules

- One `list_certificates`, one `get_certificate_chain`, one primary `sign_hash` per signing attempt (retries only after approval with the same nonce).
- Tell the user in one line which certificate will sign which document before `sign_hash`.
- v1: RSA / `sha256_rsa` over a 32-byte digest.