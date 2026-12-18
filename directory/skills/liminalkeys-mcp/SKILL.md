---
name: "liminalkeys-mcp"
description: "Sign SHA-256 digests with certificates in Liminal Keys custody via the bundled MCP connector (hash-only; private keys never enter the sandbox)."
version: "0.1.22"
---

# Liminal Keys signing via MCP

Use the plugin **Connectors** tab to **Connect** Liminal Keys. Private keys stay in Liminal Keys; the sandbox sends only digests, certificate ids, labels, and nonces.

## Flow

1. **`list_certificates`** — pass `client_nonce` (base64, at least 16 random bytes). Keep `NONCE` for later calls.
2. **`get_certificate_chain`** — `certificate_id` plus a **new** `client_nonce`. Save PEM chain locally if the format needs it.
3. Compute the **SHA-256 digest** required by the file format (for a raw file, hash the bytes; for PDF PAdES, follow format-specific rules from publisher signing documentation).
4. **`sign_hash`** — one call per digest with `certificate_id`, `digest_base64`, `document_label`, `client_nonce` (`NONCE`), optional **`previews`** (see below), and `poll_timeout_seconds` **120** when approval may apply. On `pending_approval`, retry with the same `client_nonce` and `approval_id`; never retry after `decision: denied`.

   **`previews`** (optional but **required for meaningful Approvals UI** when the user may need to approve): pass a single-item array when you can render the document being signed, for example:

   ```json
   "previews": [{ "content_type": "image/jpeg", "content_base64": "<...>" }]
   ```

   - Supported `content_type` values: `image/png`, `image/jpeg`, `image/webp`.
   - Each item’s decoded image must be **≤ 1 MiB**.
   - For PDFs and other visual documents, render **page 1** locally (sandbox code execution, image tools, or any renderer you have), encode as base64, and choose a compact JPEG/WebP/PNG. **Do not** send empty or uniform grey placeholders when you have access to the file — approvers rely on this thumbnail.
   - Omit `previews` only for non-visual digests where no thumbnail applies.
5. Embed the returned signature per your format. MCP responses are ES256-signed; verify envelopes with the bundled public verification keys shipped in this skill folder.

Optional **`timestamp`** when the user asked for a B-T token.

## PDF with visible Liminal Keys stamp

The plugin directory listing ships MCP and this skill only (no bundled local signing helper). For the full **prepare → sign_hash → finish** PDF flow with the branded on-page stamp, use the publisher’s extended connector build outside this listing folder or ask the user to contact Liminal Keys support for that path.

## Rules

- One `list_certificates`, one `get_certificate_chain`, one primary `sign_hash` per signing attempt (retries only after approval with the same nonce).
- Tell the user in one line which certificate will sign which document before `sign_hash`.
- v1: RSA / `sha256_rsa` over a 32-byte digest.