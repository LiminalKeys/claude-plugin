# Claude plugin directory — submission checklist (Liminal Keys)

Internal runbook for **Liminal Keys** on Anthropic’s software directory. **Do not submit** until Antonio signs off. This agent does **not** open the portal or submit listings.

**Repo:** [LiminalKeys/claude-plugin](https://github.com/LiminalKeys/claude-plugin) (plugin folder = repository root)  
**Status (2026-11-29):** Engineering-ready for portal **Validate**; owner steps below remain.

## Anthropic source-of-truth docs

| Topic | URL |
| --- | --- |
| Publish overview (two submission kinds) | [Publish to the directory](https://claude.com/docs/directory/publish) |
| Developer portal | **https://claude.ai/directory/manage** |
| Submit plugin (GitHub bundle) | [Submit your plugin](https://claude.com/docs/plugins/submit) |
| Plugin pre-submission checklist | [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) |
| Plugin structure reference | [Plugin structure and testing](https://claude.com/docs/plugins/build) |
| Package plugin + connector | [Decide what to include — package and list](https://claude.com/docs/connectors/building/what-to-build#package-and-list-the-plugin) |
| Submit MCP connector | [Submit a connector to the directory](https://claude.com/docs/connectors/building/submission) |
| Connector review criteria | [Connector pre-submission checklist](https://claude.com/docs/connectors/building/review-criteria) |
| Connector OAuth | [Authentication for connectors](https://claude.com/docs/connectors/building/authentication) |
| Directory terms / policy | [Anthropic Software Directory Terms](https://www.anthropic.com/legal/software-directory-terms) · [Policy](https://www.anthropic.com/legal/software-directory-policy) |
| Escalations | `directory@anthropic.com` (plugins) · `mcp-review@anthropic.com` (connectors) |

**Required dual submission:** List the **plugin bundle** and the **MCP connector** separately, even though the plugin ships `.mcp.json` pointing at the same server. Pairing gives organization dashboard, connector auth settings, and avoids duplicate tool UX when both listings are live.

---

## What engineering has ready

### Plugin manifest and marketplace

| Check | Status | Evidence |
| --- | --- | --- |
| `.claude-plugin/plugin.json` at repo root | Ready | `name`: `liminal-keys`, `version`: `0.1.13`, Apache-2.0 |
| `README.md` ≥ 40 words (prose), data handling disclosed | Ready | `README.md` — install, MCP OAuth, data flows, legal |
| `LICENSE` at repo root | Ready | Apache-2.0 |
| Listing icon | Ready | `logo.png` (~27 KiB) · `icon`: `./logo.png` |
| Documentation / support / legal URLs (HTTPS) | Ready | `documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` in `plugin.json` |
| Directory contact email | Ready | `author.email`: **liminal-keys-support@liminalkeys.com** |
| Marketplace manifest (Claude Code sideload) | Ready | `.claude-plugin/marketplace.json` — not validated by directory portal but used for `LiminalKeys/claude-plugin` installs |
| Format-agnostic listing copy | Ready | `description` / marketplace text emphasize hash signing and custody, not PDF-only |

### MCP wiring in the plugin (no server code changes in this repo)

| Check | Status | Evidence |
| --- | --- | --- |
| Remote HTTP MCP URL | Ready | `.mcp.json` → `https://mcp.liminalkeys.com/mcp` (`type`: `http`) |
| No secrets in shipped MCP config | Ready | URL-only; API key pattern documented in README for non-OAuth hosts only |
| OAuth authorization server (production) | Ready (hosted) | Issuer **https://mcp.liminalkeys.com/oauth** (facade + DCR default on Liminal Keys MCP — see `liminal-keys` `src/mcp/oauth/README.md`) |
| Claude redirect URI allowlist | Ready (hosted) | `https://claude.ai/api/mcp/auth_callback` + Claude Code loopback |

### Skills

| Check | Status | Evidence |
| --- | --- | --- |
| Skill folder layout | Ready | `skills/liminalkeys-sign/SKILL.md` + `bin/liminal-sign` + offline `wheels/` |
| Valid YAML front matter (`name`, `description` text) | Ready | `skills/liminalkeys-sign/SKILL.md` |
| Skill teaches full signing workflow | Ready | MCP `list_certificates` → `get_certificate_chain` → `prepare` → `sign_hash` → `finish` |
| No top-level `bin/` (blocks claude.ai install) | Ready | Wrapper only under `skills/liminalkeys-sign/bin/` |

### MCP server (connector listing; `liminal-keys` repo)

| Check | Status | Evidence |
| --- | --- | --- |
| Tool `title` + `readOnlyHint` / `destructiveHint` on every tool | Ready | `liminal-keys` `createMcpServer.ts` + tests |
| HTTPS production endpoint | Ready | `https://mcp.liminalkeys.com/mcp` |
| Separate read vs write tools | Ready | List/chain read-only; `sign_hash` destructive; `timestamp` write non-destructive |
| Prompt-injection-safe tool descriptions | Ready | Descriptions state behavior, not Claude steering (reviewer pass still required) |

### Expected portal “holds” (not blockers)

| Finding | Why |
| --- | --- |
| Bundled binary wheels under `skills/liminalkeys-sign/wheels/` | Directory holds uninspectable binaries; wheels are required for offline sandbox signing |
| `liminal-sign` shell wrapper executes bundled Python wheel | “Scripts the validator couldn’t follow” — mitigated by readable shell + documented paths in README |
| `packages/liminalkeys-sign/` dev tree in same repo | Source for wheels and CI; not loaded at runtime beyond shipped skill |

---

## Gaps before submit

| Gap | Owner | Notes |
| --- | --- | --- |
| Portal **Validate** on latest `main` commit | Antonio | After this PR merges: **Plugin bundle** → repo `LiminalKeys/claude-plugin`, plugin path blank (root), branch `main` |
| GitHub connected with **push** access to repo | Antonio | Required to submit/publish; Validate on public repo may skip until submit |
| Claude GitHub App on repo (if validating while private) | Antonio | Portal private-repo scan + source-upload consent |
| Make repository **public** before publish | Antonio | Allowed private through review; publish blocked while private |
| **Second submission:** MCP connector | Antonio | Same portal → **MCP connector** → URL `https://mcp.liminalkeys.com/mcp` |
| OAuth method in connector portal | Antonio | **Prefer `oauth_dcr`** (matches facade `registration_endpoint` at `https://mcp.liminalkeys.com/oauth`). Legacy **`oauth_anthropic_creds`** optional if Entra client `e2b6c883-dfa7-426e-81d9-e672218cec78` + secret still used — coordinate with infra (`liminal-keys` MCP OAuth README). Do not change MCP server code for this checklist. |
| Exercise every tool in Claude (custom connector + plugin Connectors tab) | Antonio | Portal **Test & launch** attestation |
| Reviewer **test account** + agent connection + signing cert | Antonio | Dedicated workspace user; policy allowing agent; cert for `sign_hash`; auth path without Antonio’s production identity |
| Pair plugin listing with connector listing | Antonio | After both submissions exist, link in portal per Anthropic pairing flow |
| Push webhook for version updates | Antonio | Admin on GitHub repo; optional “Check for new commits” fallback |
| Paid Claude plan + submit permission | Antonio | Pro/Max/Ultra self-serve; Team/Enterprise Owner or Directory role |

---

## Submission form: exact URL and proposed answers

**Portal:** [https://claude.ai/directory/manage](https://claude.ai/directory/manage) → **Submit new**

### A. Plugin bundle

| Step / field | Proposed value |
| --- | --- |
| Submission type | **Plugin bundle** |
| Repository | `LiminalKeys/claude-plugin` or `https://github.com/LiminalKeys/claude-plugin` |
| Plugin path | *(empty — manifest at repo root)* |
| Tracked branch / tag | `main` |
| Listing name (`displayName`) | **Liminal Keys** |
| Short description (`description` in manifest) | *See `plugin.json`* — hash/custody-first copy |
| Icon | From manifest: `./logo.png` |
| Documentation | `https://www.liminalkeys.com/docs/agents/claude/` |
| Privacy | `https://www.liminalkeys.com/privacy` |
| Terms | `https://www.liminalkeys.com/terms` |
| Support | `https://www.liminalkeys.com/docs/agents/` · **liminal-keys-support@liminalkeys.com** |
| Compliance contact email | **liminal-keys-support@liminalkeys.com** |
| **Data handling** (typical answers — confirm with counsel) | **Reads** user-provided files/digests and certificate metadata; **sends** digests, labels, nonces, and optional approval previews to **Liminal Keys MCP** (`mcp.liminalkeys.com`); **does not** store signing keys in the plugin; retention per [Privacy Policy](https://www.liminalkeys.com/privacy); **not** intended for under-18 |
| Acknowledgements | All four directory checkboxes on Compliance step |
| New versions | **GitHub push webhook** (default) |
| Auto-publish | Start with Anthropic reviewer publishes each version (default); revisit after first approval |

### B. MCP connector (separate submission)

| Step / field | Proposed value |
| --- | --- |
| Submission type | **MCP connector** |
| Connection | **Universal URL** → `https://mcp.liminalkeys.com/mcp` |
| Server name | **Liminal Keys** (≤ 100 chars) |
| One-liner (≤ 200 chars) | **Sign document digests with certificates in Liminal Keys custody. Private keys never leave Liminal Keys.** |
| Description (≤ 2000 chars) | Sign documents and files using your organization’s certificates. Claude sends only cryptographic digests and metadata to Liminal Keys; private keys stay in custody. Workspace policy and mobile approval can gate each signature. Includes tools to list certificates, fetch chains, sign a hash, and optionally timestamp. PDF signing in Claude uses the companion plugin skill for prepare/finish. Legal effect depends on your certificate and jurisdiction. |
| Categories | Productivity · Developer tools (pick closest fit in portal) |
| Documentation URL | `https://www.liminalkeys.com/docs/agents/claude/` |
| Privacy policy URL | `https://www.liminalkeys.com/privacy` |
| Support contact | **liminal-keys-support@liminalkeys.com** |
| Company | **Liminal Keys, S.L.** · `https://www.liminalkeys.com` |
| Authentication | **Required** · **OAuth 2.0** · **Dynamic Client Registration** (facade at `https://mcp.liminalkeys.com/oauth`) *or* **Anthropic-held client credentials** if still on Entra confidential client per infra runbook |
| Allowed link URIs | Optional — only if MCP App / `ui/open-link` added later; today none required |
| Data handling | Underlying API is **first-party** Liminal Keys; handles **personal data** (document metadata/digests); no health data; no sponsored content |
| Test & launch | Confirm all tools tested via MCP Inspector and Claude custom connector / plugin Connectors tab |
| Compliance | All seven connector acknowledgements |

### Test account package (for Verified / reviewer email)

Provide when Anthropic requests access (do not paste secrets in the portal body):

| Item | Proposed content |
| --- | --- |
| Login | Liminal Keys CIAM — same IdPs as Console (Google / Apple / Microsoft work or school / email OTP) via OAuth **Connect** on plugin **Connectors** tab |
| Pre-requisites | Console account; **AI agent** connection; **policy rule** allowing that agent; **signing certificate** imported or issued |
| Suggested test flow | 1) Connect MCP 2) `list_certificates` 3) upload small PDF 4) skill `prepare` → `sign_hash` (approval if required) → `finish` 5) verify signed output |
| Support if blocked | **liminal-keys-support@liminalkeys.com** |

---

## Steps only Antonio can do (ordered)

1. Merge this checklist PR and confirm **CI green** on `main`.
2. Sign in to **claude.ai** with a plan/org that can submit; **connect GitHub** with push access to `LiminalKeys/claude-plugin`.
3. Open **https://claude.ai/directory/manage** → **Submit new** → **Plugin bundle** → enter repo → **Validate** → fix any blocking findings → submit for review (do not publish until approved).
4. Repeat **Submit new** → **MCP connector** for `https://mcp.liminalkeys.com/mcp` → complete listing/auth/data steps → submit (do not publish until approved).
5. Configure connector **OAuth** (DCR vs Anthropic-held Entra client) with infra owner; smoke-test **Connect** from plugin and as standalone connector.
6. Provision **reviewer test workspace** (agent + cert + policy); respond to reviewer email with access steps.
7. When prompted, make GitHub repo **public**; complete **GitHub App** / webhook setup; **Publish** passing versions.
8. Pair connector + plugin listings in the portal when both exist.

---

## Local validation (optional, before push)

From the parent of the plugin folder (requires Claude Code CLI):

```bash
claude plugin validate ./claude-plugin
claude plugin validate ./claude-plugin --strict
```

The portal **Validate** button runs additional directory rules (README, license, scans) beyond the CLI.

---

## Related assets (out of scope for this repo)

| Asset | Location |
| --- | --- |
| MCP server implementation & OAuth facade | `liminal-keys` repository — `src/mcp/` |
| Marketing / agent docs | `https://www.liminalkeys.com/docs/agents/claude/` |
| ChatGPT directory checklist (separate product) | `liminal-keys/docs/internal/chatgpt-plugin-submission-checklist.md` |