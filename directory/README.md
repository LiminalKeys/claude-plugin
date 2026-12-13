# Liminal Keys (directory listing bundle)

**Liminal Keys** lets Claude sign file digests with certificates you control in Liminal Keys. Workspace rules and phone approval can gate each signature. Private keys never enter Claude or this connector listing.

This folder is the **Anthropic plugin directory** bundle for organizations that are not yet **Verified**. It contains only Markdown, text, JSON, and listing images. It ships the remote MCP connector and a skill for hash signing over MCP.

**Version:** 0.1.20  
**License:** Apache-2.0  
**Publisher:** Liminal Keys

## Getting started

After this connector appears in the Claude plugin directory, enable **Liminal Keys** from the listing. Open the **Connectors** tab for this listing and complete **Connect** with Liminal Keys (Google, Apple, Microsoft work or school, or email code). Do not add a duplicate Liminal Keys connector in Claude global **Connectors**.

Preview this bundle in the developer portal with plugin path **directory** on the published source.

## What this bundle includes

- Remote MCP signing endpoint (OAuth **Connect**; no secrets in the repo)
- Skill **liminalkeys-mcp** for `list_certificates`, `get_certificate_chain`, `sign_hash`, and optional `timestamp`

## PDF visible stamp

This listing is limited to MCP hash signing. PDF PAdES with the branded on-page Liminal Keys stamp is available outside this folder in the publisher’s extended connector build; contact Liminal Keys support through the portal listing for that path.

## Data

File bytes stay in the sandbox except the **digest**, **certificate id**, **label**, and **nonce** sent to MCP. Privacy and terms URLs are declared in the connector listing metadata.

## Support

Contact details are provided in the developer portal listing for this connector.

Liminal Keys is in public beta. Claude is a trademark of Anthropic, PBC; this connector is not made or endorsed by Anthropic.