---
name: skill-audit-guard
description: Batch-audits AI agent skill folders for format conformance, broken references, and dangerous bundled scripts before publishing, sharing, or installing them. Use when the user wants to check, validate, lint, or security-review one or more SKILL.md skills, or before uploading skills to claude.ai or a marketplace.
license: MIT
compatibility: Requires Python 3.9+ for the bundled audit script. No network access needed.
metadata:
  version: "1.0.1"
---

# Skill Audit Guard

Audit a whole library of agent skills in one local pass: format conformance,
broken file references, and a security scan of bundled scripts. The bundled
script is deterministic; you (the agent) explain impact and fixes.

## When to use
- Before publishing/selling/sharing skills, or uploading to claude.ai
  (strict frontmatter rules reject many public skills).
- Before installing third-party skills into a team's agent environment.
- In CI, to block merges that break skill format or add risky scripts.

## Procedure
1. **Locate the root** containing skill folders (each with a SKILL.md).
2. **Run the audit:**
   `python3 scripts/skill_audit.py <root> --format md --out audit-report.md`
   Exit code 1 means at least one ERROR/CRITICAL finding; 0 means clean
   (warnings may still exist); 2 means the path was wrong.
3. **Triage findings by severity:**
   - CRITICAL (SEC001/SEC002): hard-coded secret patterns, `curl | sh`, <!-- audit-ignore: prose mention, not usage -->
     `rm -rf /`, credential-directory access, eval(). Treat as blockers. <!-- audit-ignore: prose mention, not usage -->
     Never quote a matched secret value in your reply; refer to file+pattern.
   - ERROR (FM001-FM010, RF001): the skill will fail to load, be rejected on
     upload, or point at a missing file. Blockers for publishing.
   - WARN (FM008/FM009/FM011, BD001-BD003): quality issues — description
     without a "when", unknown fields, stub body. Fix before selling.
4. **Explain each blocker** with: what breaks, where (file), and the minimal
   fix. For FM011 (unknown top-level field), the common fix is moving
   `version:` under `metadata:` as a quoted string.
5. **Re-run after fixes** and confirm the exit code flips to 0 (or only
   accepted warnings remain). Report the before/after counts.
6. **For third-party skills**, add a manual read of any script the scanner
   flagged, plus any script that performs network calls, before recommending
   installation. The scanner is pattern-based: a clean scan is not a proof
   of safety, and your report must say so.

## Rules
- Never execute a bundled script from an untrusted skill during the audit.
- Do not auto-fix third-party skills silently; list proposed fixes first.
- Distinguish "spec violation" (fact, from the checker) from "risk judgment"
  (your assessment) in the report.

## Checks performed (summary)
FM000-FM012 frontmatter structure/name/description/unknown fields;
BD001-BD003 body heading/size/length; RF001 broken relative references;
SEC001 secret patterns; SEC002 dangerous shell/code patterns.
