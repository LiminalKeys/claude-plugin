---
name: "liminalkeys-sign"
description: "Sign content with a certificate identity in Liminal Keys custody via MCP (hash-only signing; includes optional PAdES PDF helper — private keys never in the sandbox)."
version: "0.1.16"
---

# Liminal Keys hash signing (Claude skill)

## Runtime (once per sandbox)

```bash
export SKILL_DIR="<folder containing this file>"
chmod +x "$SKILL_DIR/bin/liminal-sign"
export PATH="$SKILL_DIR/bin:$PATH"
liminal-sign --version   # must print liminalkeys-sign 0.1.16
```

`liminal-sign` installs the bundled wheel into a **content-addressed cache** under `~/.cache/liminalkeys-sign` (override with `LIMINALKEYS_SIGN_CACHE`). The cache key includes the wheel SHA-256 — **do not** run `pip install liminalkeys-sign` from PyPI or hand-roll a venv unless `liminal-sign` is missing from the skill folder.

If `liminal-sign` fails (non-zero exit, missing wheel, `python3`/`pip` error): **stop the signing attempt**, show the stderr to the user, and **do not** substitute another signing path. **Never** improvise.

MCP: admin-configured Liminal Keys endpoint only. Trust pins ship in the skill; omit `--mcp-trust-config` unless overriding.

## Workflow

Read and follow **`references/sign-workflow-shared.md`** in this skill folder for forbidden actions, the fixed four-step flow (`list_certificates` → `get_certificate_chain` → `prepare` → `sign_hash` → `finish`), hard rules, cache reset, and stamp overrides. **ChatGPT web** hosts use **`references/chatgpt-web-pades.md`** and `scripts/chatgpt_code_sign.py` instead of `liminal-sign` shell.

See `INSTALL.md` for uploading this skill and MCP connector setup.