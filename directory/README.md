# Liminal Keys (plugin directory bundle)

**Liminal Keys** lets Claude sign file digests with certificates you control in Liminal Keys. Workspace rules and phone approval can gate each signature. Private keys never enter Claude or this plugin.

This folder is the **Anthropic plugin directory** bundle for organizations that are not yet **Verified**. It contains only Markdown, text, JSON, and listing images. It ships the remote MCP connector and a skill for hash signing over MCP.

**Version:** 0.1.19  
**License:** Apache-2.0  
**Publisher:** Liminal Keys

## Getting started

After the plugin is published in the Claude plugin directory, add **Liminal Keys** from the directory listing. Open the plugin **Connectors** tab and complete **Connect** with Liminal Keys (Google, Apple, Microsoft work or school, or email code). Do not add a duplicate Liminal Keys connector in Claude global **Connectors**.

Validate or preview this bundle in the developer portal with repository **LiminalKeys/claude-plugin** and plugin path **directory**.

## What this bundle includes

- Remote MCP signing endpoint (OAuth **Connect**; no secrets in the repo)
- Skill **liminalkeys-mcp** for `list_certificates`, `get_certificate_chain`, `sign_hash`, and optional `timestamp`

## PDF visible stamp

Anthropic directory rules for non-Verified publishers do not allow the bundled offline PDF helper (Python wheels and binaries). PDF PAdES with the branded Liminal Keys stamp requires the full marketplace build at the repository root; contact support for documentation on that path.

## Data

File bytes stay in the sandbox except the **digest**, **certificate id**, **label**, and **nonce** sent to MCP. Privacy and terms URLs are declared in the plugin manifest.

## Support

liminal-keys-support@liminalkeys.com

Liminal Keys is in public beta. Claude is a trademark of Anthropic, PBC; this plugin is not made or endorsed by Anthropic.