# Skill Audit Guard — Free Sample

A free sample of **Skill Audit Guard**, a downloadable tool that audits AI-agent skill packages (folders containing `SKILL.md`) before you publish or install them.

## What's in this sample

- `sample-audit-report.md` — a real audit report produced by the tool on two fixture skills (one well-formed, one intentionally broken).
  - The broken skill triggers: name-rule violations, folder-name mismatch, an unknown frontmatter field, broken references, a secret-like pattern, and a dangerous shell pattern (download piped straight into a shell).

## What the full version does

- Audits a **whole folder of skills at once** with the included Python script (`skill_audit.py`, standard library only, runs fully offline, no pip install).
- Checks frontmatter conformance (name rules, folder-name match, length limits, unknown fields), broken references in the body, and whether the description states when the skill should be used.
- Statically scans bundled scripts for secret-like patterns, dangerous patterns, and access to credential folders.
- CI-friendly: exit codes (0/1/2) and JSON output, plus an `audit-ignore` mechanism to suppress known false positives with a recorded reason.
- Includes the SKILL.md procedure that has your agent translate findings into "what breaks / the minimal fix" and re-audit after fixes.

In a review of 1,792 published skills, 38.2% had nonconformities at a level that would be rejected on upload. Free single-file checkers exist; this product's scope is batch auditing + bundled-script scanning + CI integration.

## Get the full version

**Skill Audit Guard on Gumroad ($34.99)**
https://hariverselab.gumroad.com/l/gbsnoa

File download only — not a hosted service, not a subscription. Your skill files are never uploaded anywhere by this tool.

## Disclaimer

This is a static pattern-matching tool. It does not guarantee the safety or behavior of any skill. False positives and missed detections are possible. A "clean" result is not proof of safety. Always combine with human review before installing third-party skills.

## License of this sample

This sample may be shared freely with attribution. The full version is distributed under the license included in the Gumroad download.
