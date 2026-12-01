#!/usr/bin/env python3
"""
skill_audit.py - Skill Audit Guard (Product 2)
Batch-audits AI agent skill folders (SKILL.md + scripts) locally:
  - frontmatter conformance (Agent Skills spec: name/description rules)
  - folder/name mismatch, unknown top-level fields (claude.ai upload blockers)
  - missing "when to use" in description
  - broken relative file references in the body
  - security scan of SKILL.md and bundled scripts (dangerous shell patterns,
    hard-coded secret patterns, credential-path access)
  - body sanity (heading present, size, line count)
Outputs Markdown or JSON. Exit code 1 if any ERROR or CRITICAL finding.
No network. No external dependencies (own tiny frontmatter parser). Python 3.9+.
"""
import argparse, json, re, sys
from pathlib import Path

ALLOWED_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key pattern"),  # audit-ignore: detector definition
    (re.compile(r"ghp_[A-Za-z0-9]{30,}"), "GitHub personal token pattern"),  # audit-ignore: detector definition
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "API secret key pattern (sk-...)"),  # audit-ignore: detector definition
    (re.compile(r"(?i)(password|passwd|api[_-]?key|secret)\s*[:=]\s*['\"][^'\"]{6,}['\"]"), "hard-coded credential assignment"),  # audit-ignore: detector definition
]
DANGER_PATTERNS = [
    (re.compile(r"curl[^|\n]*\|\s*(sh|bash)"), "pipe remote script to shell (curl | sh)"),  # audit-ignore: detector definition
    (re.compile(r"wget[^|\n]*\|\s*(sh|bash)"), "pipe remote script to shell (wget | sh)"),  # audit-ignore: detector definition
    (re.compile(r"rm\s+-rf\s+/(\s|$)"), "rm -rf /"),  # audit-ignore: detector definition
    (re.compile(r"\beval\s*\("), "eval() usage"),  # audit-ignore: detector definition
    (re.compile(r"~/.ssh|/\.ssh/"), "access to .ssh directory"),  # audit-ignore: detector definition
    (re.compile(r"~/.aws|/\.aws/"), "access to .aws directory"),  # audit-ignore: detector definition
    (re.compile(r"os\.environ.*(curl|requests\.post|urllib)"), "possible env exfiltration pattern (manual review)"),  # audit-ignore: detector definition
]

def parse_frontmatter(text):
    if not text.startswith("---"):
        return None, text, "file does not start with '---'"
    parts = text.split("\n")
    end = None
    for i in range(1, len(parts)):
        if parts[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text, "frontmatter closing '---' not found"
    fm = {}
    current_key = None
    for line in parts[1:end]:
        m = re.match(r"^([A-Za-z0-9_\-]+):\s*(.*)$", line)
        if m:
            current_key = m.group(1)
            fm[current_key] = m.group(2).strip().strip('"').strip("'")
        elif current_key and line.startswith((" ", "\t")):
            fm[current_key] = (fm.get(current_key, "") + " " + line.strip()).strip()
    body = "\n".join(parts[end + 1:])
    return fm, body, None

def audit_skill(skill_md: Path):
    findings = []
    def add(sev, code, msg):
        findings.append({"severity": sev, "code": code, "message": msg})
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    folder = skill_md.parent.name
    fm, body, err = parse_frontmatter(text)
    if err:
        add("ERROR", "FM000", err)
        return {"skill": folder, "path": str(skill_md), "findings": findings}
    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        add("ERROR", "FM001", "name is missing")
    else:
        if len(name) > 64:
            add("ERROR", "FM002", f"name longer than 64 chars ({len(name)})")
        if not NAME_RE.match(name):
            add("ERROR", "FM003", "name must be lowercase letters/digits/hyphens, no leading/trailing/double hyphens")
        if name != folder:
            add("ERROR", "FM004", f"name '{name}' does not match folder '{folder}'")
        if "anthropic" in name or "claude" in name:
            add("ERROR", "FM005", "name contains reserved word (anthropic/claude)")
    if not desc:
        add("ERROR", "FM006", "description is missing")
    else:
        if len(desc) > 1024:
            add("ERROR", "FM007", f"description longer than 1024 chars ({len(desc)})")
        if len(desc) < 20:
            add("WARN", "FM008", "description is very short (<20 chars)")
        if not re.search(r"(?i)\bwhen\b|use when|使うとき|場合", desc):
            add("WARN", "FM009", "description does not say WHEN to use the skill")
        if "<" in desc or ">" in desc:
            add("ERROR", "FM010", "description contains XML angle brackets")
    compat = fm.get("compatibility", "")
    if compat and len(compat) > 500:
        add("ERROR", "FM012", f"compatibility longer than 500 chars ({len(compat)})")
    for key in fm.keys():
        if key not in ALLOWED_FIELDS:
            add("WARN", "FM011", f"unknown top-level field '{key}' (not defined in the Agent Skills spec; handling varies by platform)")
    if not re.search(r"^#{1,6}\s", body, flags=re.M):
        add("WARN", "BD001", "body has no Markdown heading")
    if len(body.strip()) < 200:
        add("WARN", "BD002", "body is shorter than 200 chars (stub?)")
    if text.count("\n") > 500:
        add("WARN", "BD003", "file longer than 500 lines (spec recommendation)")
    # broken relative references
    for target in re.findall(r"\]\(([^)]+)\)", body):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        rel = (skill_md.parent / target.split("#")[0]).resolve()
        if not rel.exists():
            add("ERROR", "RF001", f"broken relative reference: {target}")
    # security scan: SKILL.md + all bundled text files
    scan_files = [skill_md] + [p for p in skill_md.parent.rglob("*")
                               if p.is_file() and p != skill_md and p.suffix in (".py", ".sh", ".js", ".ts", ".md")]
    for f in scan_files:
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        # Line-based scan. A line containing "audit-ignore" is skipped: this is
        # the documented suppression for detector definitions and prose that
        # mentions a dangerous pattern without using it.
        seen = set()
        for line in content.splitlines():
            if "audit-ignore" in line:
                continue
            for rx, label in SECRET_PATTERNS:
                if rx.search(line) and ("SEC001", label) not in seen:
                    seen.add(("SEC001", label))
                    add("CRITICAL", "SEC001", f"{f.relative_to(skill_md.parent)}: {label}")
            for rx, label in DANGER_PATTERNS:
                if rx.search(line) and ("SEC002", label) not in seen:
                    seen.add(("SEC002", label))
                    add("CRITICAL", "SEC002", f"{f.relative_to(skill_md.parent)}: dangerous pattern: {label}")
    return {"skill": folder, "path": str(skill_md), "findings": findings}

def main(argv=None):
    ap = argparse.ArgumentParser(description="Batch audit of agent skill folders")
    ap.add_argument("root", help="Directory containing skill folders (each with SKILL.md), or a single skill folder")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root)
    if not root.exists():
        print(f"ERROR: not found: {root}", file=sys.stderr)
        return 2
    skill_files = sorted(root.rglob("SKILL.md")) if root.is_dir() else []
    if root.is_file() and root.name == "SKILL.md":
        skill_files = [root]
    results = [audit_skill(p) for p in skill_files]
    total_err = sum(1 for r in results for f in r["findings"] if f["severity"] in ("ERROR", "CRITICAL"))
    if args.format == "json":
        text = json.dumps({"skills_checked": len(results), "error_or_critical": total_err, "results": results}, indent=2, ensure_ascii=False)
    else:
        lines = ["# Skill Audit Report", "", f"- Skills checked: {len(results)}", f"- ERROR/CRITICAL findings: {total_err}", ""]
        for r in results:
            lines.append(f"## {r['skill']}")
            if not r["findings"]:
                lines.append("- OK: no findings")
            for f in r["findings"]:
                lines.append(f"- [{f['severity']}] {f['code']}: {f['message']}")
            lines.append("")
        text = "\n".join(lines) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 1 if total_err else 0

if __name__ == "__main__":
    raise SystemExit(main())
