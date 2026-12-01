# Claude plugin directory — Antonio click-through (Liminal Keys)

Internal runbook for submitting **one** directory listing: the **plugin bundle** in [LiminalKeys/claude-plugin](https://github.com/LiminalKeys/claude-plugin). The plugin already ships the remote MCP connector via root `.mcp.json` (`https://mcp.liminalkeys.com/mcp`). **Do not** open a second “MCP connector” submission unless Anthropic asks for it during review.

**Do not submit** until you are ready. Do not put credentials in this repo.

**Submit from:** commit on **`main`** with **`plugin.json` `version`: `0.1.16`** (or newer release tag) after merging the stamp page-fit fix.

## Official docs (re-checked 2026-12-01)

| Topic | URL |
| --- | --- |
| Developer portal | [https://claude.ai/directory/manage](https://claude.ai/directory/manage) |
| Submit plugin | [Submit your plugin](https://claude.com/docs/plugins/submit) |
| Pre-submission checks | [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) |
| Plugin layout | [Plugin structure and testing](https://claude.com/docs/plugins/build) |
| Directory policy | [Software Directory Policy](https://www.anthropic.com/legal/software-directory-policy) · [Terms](https://www.anthropic.com/legal/software-directory-terms) |
| Escalation | `directory@anthropic.com` |

---

## Engineering status (what blocks vs holds)

### Ready (no code changes needed for portal Validate)

| Item | Value |
| --- | --- |
| Repository | `LiminalKeys/claude-plugin` (public) |
| Plugin folder | Repository **root** (`.claude-plugin/plugin.json` at root) |
| Plugin `name` | `liminal-keys` |
| `displayName` | Liminal Keys |
| Bundled MCP | `.mcp.json` → `https://mcp.liminalkeys.com/mcp`, `type: http`, no secrets |
| OAuth (production) | Users **Connect** on plugin **Connectors** tab; authorization server **`https://mcp.liminalkeys.com/oauth`** (Liminal Keys MCP OAuth facade + DCR; no client secret in the plugin) |
| Icon | `logo.png` (~27 KiB), `icon`: `./logo.png` |
| License | Apache-2.0 (`LICENSE` at root) |
| README | `README.md` (install, data flows, legal — directory uses it as listing body) |
| Privacy | `https://www.liminalkeys.com/privacy` (`privacyPolicyUrl`) |
| Terms | `https://www.liminalkeys.com/terms` (`termsOfServiceUrl`) |
| Documentation | `https://www.liminalkeys.com/docs/agents/claude/` |
| Support page | `https://www.liminalkeys.com/docs/agents/` |
| Support email | **liminal-keys-support@liminalkeys.com** (`author.email` + compliance step) |
| Stamp overflow fix | **0.1.16** — CropBox/MediaBox clamp (same class of fix as liminal-keys ChatGPT path) |

### Expected reviewer **holds** (submit anyway; explain in review if asked)

| Hold | Why |
| --- | --- |
| Bundled wheels under `skills/liminalkeys-sign/wheels/` | Offline CPython deps; binary inspection hold |
| `skills/liminalkeys-sign/bin/liminal-sign` shell wrapper | Invokes bundled wheel; “Scripts the validator couldn’t follow” |
| `packages/liminalkeys-sign/` in repo | Dev source + CI; not runtime except via wheel |

### Not blockers today

| Item | Note |
| --- | --- |
| Separate MCP connector listing | **Skip** — Antonio’s decision: single plugin listing only |
| Repo already public | No “publish needs public repository” gate for this repo |

---

## Portal walkthrough — copy/paste for Antonio

### 0. Prerequisites (before [directory/manage](https://claude.ai/directory/manage))

1. **Claude plan:** Pro, Max, Ultra, or Team/Enterprise **Owner** (or member with Directory permission on Enterprise).
2. **GitHub:** Sign in to claude.ai with the org you will submit under → connect GitHub → account must **push** to `LiminalKeys/claude-plugin`.
3. **Optional:** Install Claude Code and run `claude plugin validate ./` from the parent of a local clone (portal runs stricter checks).
4. **Merge target:** Ensure `main` includes **0.1.16** (stamp page-fit) and this checklist.

### 1. Open submission

1. Go to [https://claude.ai/directory/manage](https://claude.ai/directory/manage).
2. **Submit new**.
3. **What would you like to submit?** → **Plugin bundle** (not “MCP connector”).

### 2. Source

| Field | Enter |
| --- | --- |
| **Repository** | `LiminalKeys/claude-plugin` |
| **Plugin path** | *(leave empty)* |
| **Branch or tag** | `main` *(or a release tag e.g. `v0.1.16` after tagging)* |

1. **Validate** → fix any **Blocking** findings in the repo → push → **Re-validate** on the same form (validation is commit-specific).
2. Continue only when there are no Blocking results.

### 3. Listing details (from manifest + README; edit repo if wrong)

| Portal / listing field | Proposed text |
| --- | --- |
| **Display name** | Liminal Keys |
| **Short description** (`plugin.json` `description`) | Sign documents and files in Claude with your organization's certificates. Only the hash leaves the chat; private keys stay in Liminal Keys. Workspace policy and phone approval can gate every signature; PDFs may show a visible stamp; other formats are supported. |
| **Documentation URL** | `https://www.liminalkeys.com/docs/agents/claude/` |
| **Privacy policy URL** | `https://www.liminalkeys.com/privacy` |
| **Terms URL** | `https://www.liminalkeys.com/terms` |
| **Support URL** | `https://www.liminalkeys.com/docs/agents/` |
| **Homepage** | `https://www.liminalkeys.com` |
| **Publisher** | Liminal Keys |
| **Icon** | From repo `logo.png` (via manifest `icon`) |

### 4. Data handling (suggested answers — confirm with counsel)

| Question | Suggested answer |
| --- | --- |
| Reads/stores personal data? | **Yes** — user-uploaded files and digests; certificate metadata; optional approval preview images for PDFs. |
| Sends data outside declared connectors? | **No** beyond the bundled Liminal Keys MCP (`mcp.liminalkeys.com`) and the user’s Claude/Anthropic provider for chat/sandbox. |
| Data retention | Per [Privacy Policy](https://www.liminalkeys.com/privacy) on Liminal Keys service; plugin does not persist signing keys. |
| Intended for under 18? | **No** |

### 5. Compliance

| Field | Value |
| --- | --- |
| **Contact email** | liminal-keys-support@liminalkeys.com |
| **Acknowledgements** | Check all four (directory terms, policy, accurate listing, maintain security). |

### 6. Review and submit

| Setting | Recommendation |
| --- | --- |
| **How new versions reach the directory** | **GitHub push webhook** (default) + scheduled check |
| **Auto-publish passing versions** | Leave default (reviewer publishes first version) unless Anthropic offers auto-publish after approval |
| **Submit for review** | Only when happy with Validate + checklist |

After submit: install **Claude GitHub App** on the repo if prompted; **Set up push updates** (needs GitHub admin).

### 7. MCP / OAuth (no extra portal listing — user Connect flow)

The plugin ships `.mcp.json`:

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

**What reviewers/users do in Claude:**

1. Add plugin from directory (after publish).
2. Open plugin **Connectors** tab → **Connect** (do **not** also add a duplicate custom Liminal Keys connector in global settings).
3. OAuth via **`https://mcp.liminalkeys.com/oauth`** (DCR; Claude redirect `https://claude.ai/api/mcp/auth_callback`).

**Portal note:** Anthropic docs describe an optional *separate* MCP connector listing for dashboard/metrics. Liminal Keys is submitting **plugin only**; bundled MCP is declared in the plugin repo and README.

---

## Reviewer test account (Antonio prepares — never commit secrets)

Provide access **only** when Anthropic emails or the portal asks (Test & launch / Verified review).

### Workspace to provision

| Item | Requirement |
| --- | --- |
| **Tenant** | Liminal Keys **complimentary / beta** plan workspace used for directory review (not Antonio’s personal production tenant) |
| **Sign-in** | Same CIAM flow as Console (Google, Apple, Microsoft work/school, or email OTP) |
| **Agent** | One **AI agent** connection created in Console → **AI agents** |
| **Policy** | Console → **Policy rules**: rule allowing that agent (e.g. allow or require approval) → **Apply policy** |
| **Certificate** | Test signing certificate imported or issued in Console, usable by that agent |
| **Sample PDF** | Small non-sensitive PDF (e.g. 1–2 page contract sample) Antonio attaches in chat for the test |

### Steps for the reviewer (send as numbered instructions)

1. Install **Liminal Keys** plugin from the submission preview or directory draft.
2. Enable **code execution** in Claude if prompted for the signing skill.
3. Plugin **Connectors** → **Connect** → sign in with the **dedicated review account** you provide.
4. If prompted, select the **review agent** connection.
5. Upload the **sample PDF**.
6. Prompt: *Sign this PDF with my Liminal Keys certificate and show a brief validation summary.*
7. Expected: visible Liminal Keys stamp **fully inside page margins** (0.1.16 page-fit); signed PDF downloadable; `sign_hash` completes (approval flow only if policy requires it).

### What to send Anthropic (secure channel only)

- Review account login method (e.g. “email OTP to …” or IdP you enable for that user).
- Console URL: `https://console.liminalkeys.com`
- Which agent connection name/GUID to pick.
- Note that MFA/SMS should be disabled or reachable for reviewers if you use OTP.
- Support contact: **liminal-keys-support@liminalkeys.com**

---

## Gaps only Antonio can close

| Step | Owner |
| --- | --- |
| Create complimentary/beta review tenant + agent + cert + policy | Antonio |
| Portal Validate → Submit for review → Publish | Antonio |
| Connect GitHub + Claude GitHub App + webhook | Antonio |
| Respond to reviewer holds (wheels/shell scripts) with README + this doc | Antonio |
| Email `directory@anthropic.com` if duplicate-submission or org mismatch | Antonio |

---

## Version / ref to submit

| Ref | When |
| --- | --- |
| **`main` @ `0.1.16`** | After PR merge + tag `v0.1.16` (recommended tracked ref) |
| **Tag `v0.1.16`** | Optional tracked branch/tag in portal for immutable review snapshot |

Bundled helper: `liminalkeys-sign` **0.1.16** wheel in `skills/liminalkeys-sign/wheels/`.