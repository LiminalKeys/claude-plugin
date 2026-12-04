# Liminal Keys (plugin directory bundle)

**Liminal Keys** lets Claude sign file digests with certificates you control in Liminal Keys. Policy and phone approval can gate each signature. Private keys never enter Claude or this plugin.

This folder (`directory/`) is the **Anthropic plugin directory** bundle for organizations that are not yet **Verified**. It contains only Markdown, text, JSON, and listing images. It ships the remote MCP server and a skill for hash signing over MCP.

**Version:** 0.1.17  
**License:** Apache-2.0  
**Publisher:** Liminal Keys · https://www.liminalkeys.com

## Install

1. Add the plugin from the Claude plugin directory after it is published (or validate this folder path in the developer portal).
2. Open **Connectors** and **Connect** with Liminal Keys (Google, Apple, Microsoft work or school, or email code).
3. Do not duplicate a custom Liminal Keys connector in global settings.

Portal **plugin path:** `directory` (repository `LiminalKeys/claude-plugin`).

## What this bundle includes

- `.mcp.json` → `https://mcp.liminalkeys.com/mcp` (OAuth **Connect**; no secrets in the repo)
- Skill `liminalkeys-mcp` for `list_certificates`, `get_certificate_chain`, `sign_hash`, and optional `timestamp`

## PDF visible stamp

Directory policy does not allow the bundled offline `liminalkeys-sign` helper (Python wheels and binaries). PDF PAdES with the branded Liminal Keys stamp needs the **full marketplace plugin** at the repository root; see https://www.liminalkeys.com/docs/agents/claude/.

## Optional API key

Default auth is **Connect** on the Connectors tab. If your client cannot use MCP OAuth yet, set **Agent API key (optional)** in plugin settings to an `lkag_…` key from Console → AI agents. Do not commit keys.

## Data

File bytes stay in the sandbox except the **digest**, **certificate id**, **label**, and **nonce** sent to MCP. See the [privacy policy](https://www.liminalkeys.com/privacy) and [terms](https://www.liminalkeys.com/terms).

## Support

liminal-keys-support@liminalkeys.com · https://www.liminalkeys.com/docs/agents/

Liminal Keys is in public beta. Claude is a trademark of Anthropic, PBC; this plugin is not made or endorsed by Anthropic.