# Skill Audit Guard

**Free, local, one-pass auditing for AI agent skills — before you install, share, or publish them.**

Installing a skill means letting someone else's instructions *and bundled scripts* run inside your agent. Publishing one means a strict format check decides whether it even uploads. Skill Audit Guard scans a whole library of `SKILL.md` skills in a single pass and reports format violations, broken references, and dangerous script patterns — deterministically, offline, with the Python standard library only.

> 📖 日本語の導入マニュアルは [MANUAL.md](MANUAL.md) にあります。

## Why this exists

A November 2026 survey of 1,792 published skills ([Simplify Software](https://simplify-software.org/blog/skill-md-format)) found that **38.2% would be rejected on upload** for format reasons alone — before anyone even looks at what the bundled scripts do. Most authors never check. Most installers never read. This tool is the check.

## See it catch a bad skill

The `examples/` folder contains a deliberately broken skill. Running the audit on it produces this (full report: [examples/sample-audit-report.md](examples/sample-audit-report.md)):

```
## bad-skill
- [ERROR] FM003: name must be lowercase letters/digits/hyphens, no leading/trailing/double hyphens
- [ERROR] FM004: name 'Bad_Skill_Name' does not match folder 'bad-skill'
- [ERROR] RF001: broken relative reference: references/missing.md
- [CRITICAL] SEC001: scripts/leak.py: GitHub personal token pattern
- [CRITICAL] SEC002: scripts/setup.sh: dangerous pattern: pipe remote script to shell (curl | sh)
```

The clean skill next to it passes with zero findings.

## Quick start

Requirements: Python 3.9+. No pip installs, no network, everything runs locally.

**As a standalone script / CI check:**

```bash
python3 scripts/skill_audit.py <folder-containing-skills> --format md --out audit-report.md
```

Exit codes: `0` = no ERROR/CRITICAL findings (warnings may remain), `1` = at least one ERROR/CRITICAL finding, `2` = bad path.

**As an agent skill:** copy this folder into your skills directory (e.g. `.claude/skills/skill-audit-guard/`) and ask your agent to "audit these skills before publishing". See [SKILL.md](SKILL.md) for the procedure the agent follows.

## What it checks

| Code | Area | Examples |
|---|---|---|
| FM000–FM012 | Frontmatter format | Missing/invalid `name` or `description`, name–folder mismatch, reserved words, over-length fields, unknown top-level fields |
| BD001–BD003 | Body quality | Stub bodies, missing structure |
| RF001 | References | Relative links in SKILL.md that point to files that don't exist |
| SEC001 | Secrets | Hard-coded credential patterns (e.g. GitHub tokens) in bundled scripts |
| SEC002 | Dangerous patterns | `curl \| sh`, `rm -rf /`, eval of remote code, credential-directory access |

Prose that merely *mentions* a dangerous pattern can be exempted with an `audit-ignore` marker — this repository's own files use it, and the tool audits itself clean.

## Layout

- `scripts/skill_audit.py` — the auditor (single file, stdlib only)
- `SKILL.md` — the skill definition, if you install it as a skill
- `MANUAL.md` — full manual (Japanese)
- `examples/` — `good-skill`, `bad-skill`, and the audit report the tool produces for them

## License

MIT — see [LICENSE](LICENSE). Use it, fork it, ship it in your pipeline.

## More from Hariverse Labs

Skill Audit Guard is free. We build small, single-purpose developer tools and sell them cheaply when they're worth charging for:

- BOOTH shop: https://hariverselabs.booth.pm/
- Gumroad: https://hariverselab.gumroad.com/

If this tool saved you from shipping a broken (or dangerous) skill, a ⭐ on this repo helps other skill authors find it.
