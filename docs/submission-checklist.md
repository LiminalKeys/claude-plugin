# Claude plugin directory — submission (Liminal Keys)

Runbook for submitting the **plugin bundle** from [LiminalKeys/claude-plugin](https://github.com/LiminalKeys/claude-plugin). Remote MCP ships in each bundle via `.mcp.json` (`https://mcp.liminalkeys.com/mcp`). **Do not** open a second “MCP connector” submission unless Anthropic asks during review.

**Do not submit** until Validate has no **Blocking** findings. Do not put credentials in this repo.

## Non-Verified org: use the `directory/` bundle

Anthropic’s directory **blocks** repositories whose plugin folder contains files outside **md / txt / json / yaml / png / jpeg / gif / webp / ico**, plus any `AGENTS.md`, `CLAUDE.md`, or `CLAUDE.local.md` (any case). Verified organizations may ship scripts, wheels, and other binaries; **Liminal Keys is not Verified**, so the listing must use the slim bundle.

| Item | Value |
| --- | --- |
| Repository | `LiminalKeys/claude-plugin` |
| **Plugin path** | **`directory`** ← required for non-Verified |
| Branch / tag | `main` (or release tag after merge) |
| Manifest version | `0.1.26` in `directory/.claude-plugin/plugin.json` |
| Icon | `directory/.claude-plugin/icon.png` |
| Marketplace / full PDF stamp | Repository **root** (empty plugin path) — **not** for directory Validate |

The root marketplace build keeps `skills/liminalkeys-sign` (offline `liminal-sign` wheel) for existing GitHub marketplace users. The directory bundle is **MCP + skill only**; PDF PAdES with the branded stamp still needs the root marketplace install (documented in `directory/README.md`).

CI: `python scripts/ci/check_directory_bundle.py` enforces the allowlist under `directory/`.

## Official docs

| Topic | URL |
| --- | --- |
| Developer portal | [https://claude.ai/directory/manage](https://claude.ai/directory/manage) |
| Submit plugin | [Submit your plugin](https://claude.com/docs/plugins/submit) |
| Pre-submission checks | [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) |
| Directory policy | [Software Directory Policy](https://www.anthropic.com/legal/software-directory-policy) |

## Directory text policy (0.1.26)

Document exact **`mcp-response-v1`** envelope verification in `directory/skills/liminalkeys-mcp/SKILL.md` (plain prose; no fenced blocks or hostnames). Tighten the page-1 preview ask-before-`sign_hash` rule so Claude does not skip consent.

## Directory text policy (0.1.25)

Anthropic’s automated policy for **`0.1.24`** blocked: listing text pointed users to a **separate custom connector / extended build outside the submitted folder** (`directory/skills/liminalkeys-mcp/SKILL.md`, PDF stamp section). Security scan still passed; keep explicit opt-in preview behavior and other `0.1.24` text rules.

| File | Fix in `0.1.25` |
| --- | --- |
| `directory/skills/liminalkeys-mcp/SKILL.md` | Remove prose that sends users to another connector, build, or tool outside this listing; describe only the declared MCP signing flow. |
| `scripts/ci/check_directory_policy.py` | Flag wording that redirects to separate or extended connectors, builds, or plugins outside the bundle. |

## Directory text policy (0.1.24)

Anthropic’s automated policy for **`0.1.23`** blocked under **text changed in a plugin with commands** (`skills/liminalkeys-mcp/SKILL.md`: domain, fenced JSON example, links). Security scan still passed; keep explicit opt-in preview behavior.

| File | Fix in `0.1.24` |
| --- | --- |
| `directory/skills/liminalkeys-mcp/SKILL.md` | No domains, URLs, markdown links, or fenced code blocks; describe `previews` in prose; consent wording without hostname. |
| `directory/README.md` | Same for data-handling disclosure (connected signing service, Approvals app). |
| `scripts/ci/check_directory_policy.py` | Drop MCP-host allowlist; enforce fenced blocks and markdown links in scanned markdown. |

## Directory text policy (0.1.20)

Anthropic’s automated **Needs changes** check for `0.1.19` still flagged **`directory/NOTICE`** and **`directory/README.md`** under the **install** rule (wheel/package prose, contact email, and repository references).

| File | Scanner category | Fix in `0.1.20` |
| --- | --- | --- |
| `directory/README.md` | install | Remove wheel/binary/Python prose, bare domains, email, and owner/repo path strings; point support to portal listing metadata. |
| `directory/NOTICE` | install | Minimal copyright line only (no bundled-asset or skill path prose). |
| `directory/skills/liminalkeys-mcp/SKILL.md` | (passed `0.1.19`) | Reword remaining Python/marketplace/repository references. |

Earlier `0.1.19` fixes remain: `liminalkeys_mcp_trust.prod.json` removed from the bundle; `liminalkeys-mcp-keys.json` retains the public JWK.

CI: `python scripts/ci/check_directory_policy.py` scans **`NOTICE`** and **`README.md`** (not skipped) with `\binstall\w*\b` and related guardrails. **`directory/.mcp.json`** and URL fields in **`plugin.json`** are exempt.

## Validator findings vs fixes (0.1.17)

| Finding | Fix in this release |
| --- | --- |
| **Blocking:** `AGENTS.md` / disallowed file types at repo root | Removed `AGENTS.md` (content → `docs/ci-runners.md`). Portal **plugin path `directory`** so wheels, Python, shells, and `.bin` assets are outside the submitted folder. |
| **Refused:** image/font names in commands/scripts | Full skill at root: reworded `SKILL.md` / `INSTALL.md` to avoid bundled asset filenames in commands. Directory skill has no local scripts. |
| **Refused:** `lk-watermark-device-rgb.bin` | Not in `directory/` bundle; root-only inside the wheel (marketplace). |
| **Refused:** credential from user machine (`plugin.json`) | `userConfig.agentApiKey` (`sensitive: true`) on root and directory manifests; README uses plugin settings instead of environment variables. Shipped `.mcp.json` stays URL-only (OAuth Connect). |
| **Warning:** unrecognized `plugin.json` fields | Dropped `homepage`, `repository`, `documentationUrl`, `supportUrl`, `keywords` (listing URLs come from README / portal form). |
| **Note:** icon location | `icon`: `.claude-plugin/icon.png` (root and `directory/`). `logo.png` remains at repo root for legacy references. |

## Portal walkthrough — Source step

1. [directory/manage](https://claude.ai/directory/manage) → **Submit new** → **Plugin bundle**.
2. Repository: `LiminalKeys/claude-plugin`.
3. **Plugin path:** `directory` (not empty).
4. Branch: your PR branch or `main` after merge.
5. **Validate** → fix **Blocking** → push → **Re-validate**.

## Listing fields (from `directory/` manifest + README)

| Field | Value |
| --- | --- |
| Display name | Liminal Keys |
| Short description | From `directory/.claude-plugin/plugin.json` `description` |
| Documentation | `https://www.liminalkeys.com/docs/agents/claude/` |
| Privacy | `https://www.liminalkeys.com/privacy` |
| Terms | `https://www.liminalkeys.com/terms` |
| Support | `https://www.liminalkeys.com/docs/agents/` |
| Contact email | liminal-keys-support@liminalkeys.com |

## MCP / Connect

```json
{
  "mcpServers": {
    "liminal-keys": {
      "type": "http",
      "url": "https://mcp.liminalkeys.com/mcp"
    }
  }
}
```

Users **Connect** on the plugin **Connectors** tab (`https://mcp.liminalkeys.com/oauth`).

## Reviewer test account

**Claude** steps: [liminal-keys `docs/internal/directory-reviewer-setup-notes.md`](https://github.com/LiminalKeys/liminal-keys/blob/main/docs/internal/directory-reviewer-setup-notes.md) — no secrets in git.

Prompt: create a one-page PDF, sign with Liminal Keys, show validation summary. **Note:** directory bundle reviewers exercising **PDF visible stamp** may need the **root** marketplace plugin or org verification later; MCP hash signing works from `directory/` alone.

## Version to submit

| Ref | When |
| --- | --- |
| `main` @ **`0.1.17`** | After this PR merges |
| Tag `v0.1.17` | Optional immutable portal ref |

Full marketplace wheel: `liminalkeys-sign` **0.1.17** at repository root (`skills/liminalkeys-sign/wheels/`).