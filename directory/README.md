# Liminal Keys

Liminal Keys lets you sign file digests with certificates you control in Liminal Keys. Workspace rules and phone approval can gate each signature. Private keys stay in Liminal Keys and never enter Claude.

**Version:** 0.1.22  
**License:** Apache-2.0  
**Publisher:** Liminal Keys

## Capabilities

- Remote MCP signing service for hash signing over OAuth
- Certificate listing, certificate chain retrieval, SHA-256 digest signing, and optional timestamping

## Data handling

Document bytes stay in your session. Only the digest, certificate identifier, document label, and request nonce are sent for signing.

## Disclaimer

Liminal Keys is in public beta. Claude is a trademark of Anthropic, PBC. Liminal Keys is not made or endorsed by Anthropic.