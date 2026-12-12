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
| Manifest version | `0.1.19` in `directory/.claude-plugin/plugin.json` |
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

## Directory text policy (0.1.19)

Anthropic’s automated **Needs changes** check for `0.1.18` refused **“Files with commands or web addresses”** on the `directory/` bundle:

| File | Scanner category | Fix in `0.1.19` |
| --- | --- | --- |
| `directory/README.md` | settings, credentials, hooks, or agents | Remove install/API-key prose, bare domains, and manifest filename references; use **Getting started** instead of **Install**. |
| `directory/NOTICE` | install | Directory-only copyright notice (no wheel/skill install paths). |
| `directory/skills/liminalkeys-mcp/SKILL.md` | install | Remove marketplace install steps and URLs; point verification to bundled keys only. |
| `directory/skills/liminalkeys-mcp/liminalkeys_mcp_trust.prod.json` | download, web address, or link | **Removed** from directory bundle; `liminalkeys-mcp-keys.json` retains the public JWK (same key material). Trust host pins remain in the marketplace `liminalkeys-sign` package only. |

CI: `python scripts/ci/check_directory_policy.py` (heuristic guardrails). **`directory/.mcp.json`** still carries the production MCP endpoint URL and was not flagged.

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