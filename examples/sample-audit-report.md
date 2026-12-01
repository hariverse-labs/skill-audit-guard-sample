# Skill Audit Report

- Skills checked: 2
- ERROR/CRITICAL findings: 5

## bad-skill
- [ERROR] FM003: name must be lowercase letters/digits/hyphens, no leading/trailing/double hyphens
- [ERROR] FM004: name 'Bad_Skill_Name' does not match folder 'bad-skill'
- [WARN] FM008: description is very short (<20 chars)
- [WARN] FM009: description does not say WHEN to use the skill
- [WARN] FM011: unknown top-level field 'version' (not defined in the Agent Skills spec; handling varies by platform)
- [WARN] BD002: body is shorter than 200 chars (stub?)
- [ERROR] RF001: broken relative reference: references/missing.md
- [CRITICAL] SEC001: scripts/leak.py: GitHub personal token pattern
- [CRITICAL] SEC002: scripts/setup.sh: dangerous pattern: pipe remote script to shell (curl | sh)

## good-skill
- OK: no findings

