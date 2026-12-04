---
name: "liminalkeys-mcp"
description: "Sign SHA-256 digests with certificates in Liminal Keys custody via the bundled MCP connector (hash-only; private keys never enter the sandbox)."
version: "0.1.17"
---

# Liminal Keys signing via MCP

Use the plugin **Connectors** tab to **Connect** Liminal Keys (`https://mcp.liminalkeys.com/mcp`). Private keys stay in Liminal Keys; the sandbox sends only digests, certificate ids, labels, and nonces.

## Flow

1. **`list_certificates`** — pass `client_nonce` (base64, at least 16 random bytes). Keep `NONCE` for later calls.
2. **`get_certificate_chain`** — `certificate_id` plus a **new** `client_nonce`. Save PEM chain locally if the format needs it.
3. Compute the **SHA-256 digest** required by the file format (for a raw file, hash the bytes; for PDF PAdES, follow format-specific rules on https://www.liminalkeys.com/docs/agents/claude/).
4. **`sign_hash`** — one call per digest with `certificate_id`, `digest_base64`, `document_label`, `client_nonce` (`NONCE`), and `poll_timeout_seconds` **120** when approval may apply. On `pending_approval`, retry with the same `client_nonce` and `approval_id`; never retry after `decision: denied`.
5. Embed the returned signature per your format. MCP responses are ES256-signed; verification keys are published at `https://mcp.liminalkeys.com/.well-known/liminalkeys-mcp-keys.json`.

Optional **`timestamp`** when the user asked for a B-T token.

## PDF with visible Liminal Keys stamp

The Anthropic **plugin directory** listing ships MCP and this skill only (no bundled Python helper). For the full **prepare → sign_hash → finish** PDF flow with the branded on-page stamp, install the **marketplace** build from the repository root (`LiminalKeys/claude-plugin`, sync marketplace, add **Liminal Keys**) or see https://www.liminalkeys.com/docs/agents/claude/.

## Rules

- One `list_certificates`, one `get_certificate_chain`, one primary `sign_hash` per signing attempt (retries only after approval with the same nonce).
- Tell the user in one line which certificate will sign which document before `sign_hash`.
- v1: RSA / `sha256_rsa` over a 32-byte digest.