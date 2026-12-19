# Liminal Keys

Liminal Keys lets you sign file digests with certificates you control in Liminal Keys. Workspace rules and phone approval can gate each signature. Private keys stay in Liminal Keys and never enter Claude.

**Version:** 0.1.25  
**License:** Apache-2.0  
**Publisher:** Liminal Keys

## Capabilities

- Remote MCP signing service for hash signing over OAuth
- Certificate listing, certificate chain retrieval, SHA-256 digest signing, and optional timestamping

## Data handling

Signing is **hash-only by default**: document bytes stay in your session; only the SHA-256 digest, certificate identifier, document label, and request nonce are sent to Liminal Keys for signing. With your **explicit opt-in**, an optional page-1 preview image may also be sent to the connected Liminal Keys signing service so approvers can recognize the document in the Liminal Keys Approvals mobile app during phone approval.

## Disclaimer

Liminal Keys is in public beta. Claude is a trademark of Anthropic, PBC. Liminal Keys is not made or endorsed by Anthropic.