# Obsidian Vault Auditor

> Automated health checks for your Obsidian vault. Find broken links, orphan notes, stale tasks, and missing frontmatter.

**Built by:** Kevin LaCombe ([LaCombeAI](https://lacombeai.com))  
**License:** MIT  
**Status:** Production-ready

---

## Quick Start

### Installation

```bash
claude skills add kevin-lacombe/obsidian-vault-auditor
```

### Usage

```
/vault-audit /path/to/your/vault
```

Example:
```
/vault-audit ~/Desktop/Obsidian/My\ business\ Ideas
```

---

## What It Does

Scans your Obsidian vault and reports:

| Issue | What It Finds | Example |
|-------|---------------|---------|
| 🔴 **Broken Links** | Wikilinks to notes that don't exist | `[[NonexistentNote]]` in `Project.md` |
| 🔴 **Orphan Notes** | Notes with zero incoming references | `ObsoleteIdea.md` not linked anywhere |
| 🟡 **Stale Tasks** | Overdue items in daily/task notes | `- [ ] Follow up with client` (due 2026-05-15) |
| 🟡 **Missing Frontmatter** | Notes without YAML metadata block | Files without `---` headers |
| 🟢 **Empty Files** | Notes with no content | Zero-byte files after refactoring |

---

## Example Output

Run the audit:
```bash
/vault-audit ~/Obsidian/My\ business\ Ideas
```

Get back:
```json
{
  "summary": {
    "total_notes": 247,
    "issues_found": 12,
    "broken_links": 3,
    "orphan_notes": 5,
    "stale_tasks": 2,
    "missing_frontmatter": 2
  },
  "issues": [
    {
      "type": "broken_link",
      "file": "05 - Projects/ProjectA.md",
      "link": "[[NonexistentNote]]",
      "line": 15,
      "fix": "Update link to [[CorrectNote]] or delete if reference is stale"
    },
    {
      "type": "orphan_note",
      "file": "Knowledge/ObsoleteIdea.md",
      "incoming_links": 0,
      "in_index": false,
      "fix": "Link from index, archive, or delete if truly obsolete"
    }
  ],
  "markdown_report": "# Vault Audit Report\n\n## Summary\n- Total notes: 247\n- Issues found: 12\n\n## Broken Links (3)\n- Project.md:15 → [[NonexistentNote]]\n..."
}
```

---

## Use Cases

### 1. Personal Knowledge Management

Keep your Obsidian vault healthy as it grows:

```bash
# Weekly audit during Sunday maintenance
/vault-audit ~/Obsidian/PersonalVault
```

**Real-world example (Kevin's vault):**
- 250+ notes for LaCombeAI business operations
- 70+ skills stored as markdown
- Daily updates → orphan notes accumulate
- Weekly audit finds 5-15 issues
- Takes 2 minutes vs. 30 minutes manual review

### 2. Team Knowledge Base

Ensure collaborative vaults stay linked and current:

```bash
# Monthly team vault health check
/vault-audit ~/shared-team-wiki
```

**Output:** Broken references that confuse new team members, stale content that needs archiving.

### 3. Vault Maintenance Automation

Schedule daily audits in Claude Code:

```bash
claude schedule "Daily vault audit" --cron "0 6 * * *" --prompt "/vault-audit ~/Obsidian"
```

Runs automatically at 6 AM, appends findings to a daily log.

---

## How It Works

The auditor is an AI agent that:

1. **Scans** your vault directory structure (`os.walk()`)
2. **Parses** all `.md` files for:
   - Wikilinks: `[[Note Name]]` patterns
   - Frontmatter: YAML blocks at top of files
   - Tasks: lines starting with `- [ ]` (incomplete) or `- [x]` (complete)
   - Metadata: file creation/modification dates
3. **Cross-references** links against actual files
4. **Validates** frontmatter structure (required fields: `date`, `type`, `tags`)
5. **Checks** task due dates against current date
6. **Generates** structured JSON report + human-readable markdown summary
7. **Returns** both formats (pick what you need)

**Performance:** 600-note vault in <2 seconds (read-only, no modifications)

---

## LaCombeAI Case Study: How This Skill Was Built

### The Problem

Kevin manages a 250+ note Obsidian vault for his LaCombeAI business. Notes are created daily:
- Project notes (5-Projects/)
- Client info (6-Clients/)
- Learning/research (8-Learning/)
- Daily logs (Daily/)

Every refactor, references break. Orphan notes pile up. Manual cleanup takes 30 minutes.

### The Solution

Built an AI agent skill that:
1. Reads vault structure
2. Validates all wikilinks
3. Reports issues with exact file paths + line numbers
4. Suggests fixes

### The Result

**Before:**
- 30 minutes manual review
- Inconsistent findings (easy to miss orphan notes)
- Reactive (only audits when Kevin remembers)

**After:**
- 2-minute automated audit
- 100% coverage (finds all broken links)
- Can schedule daily (proactive)

### Why This Matters for Agents

This skill **proves that agents can maintain knowledge bases autonomously:**
- Agents read vault structure
- Agents validate references
- Agents report findings
- Agents suggest fixes (next version)

This is the foundation for **"AI agent retainers"** — monthly subscriptions where an agent maintains your vault, blog, or docs for you.

---

## Installation & Troubleshooting

### Prerequisites

- Claude Code (v2.1+)
- Python 3.10+ (for local runs)
- Bash/shell (for CLI)

### Install

```bash
# One-liner
claude skills add kevin-lacombe/obsidian-vault-auditor

# Or clone and install locally
git clone https://github.com/kevin-lacombe/obsidian-vault-auditor
cd obsidian-vault-auditor
python vault_auditor.py ~/path/to/vault
```

### Troubleshooting

**Q: "Vault path not found"**  
A: Use absolute path: `/Users/you/Documents/Obsidian` not `~/Obsidian` (tilde may not expand)

**Q: "No issues found" but I know there are broken links**  
A: Vault structure may use different naming. Check that wikilinks follow `[[Note Name]]` format (case-sensitive).

**Q: Can it auto-fix issues?**  
A: v1.0 reports only. v1.1 (coming Jun 30) will offer auto-fix for orphan notes and missing frontmatter.

---

## Roadmap

| Version | Feature | ETA |
|---------|---------|-----|
| ✅ 1.0 | Core audit (broken links, orphan notes, stale tasks) | Jun 2026 |
| 🔄 1.1 | Auto-fix suggestions (move, delete, add to index) | Jun 30 |
| 📋 1.2 | Scheduled audits (daily, weekly, monthly) | Jul 15 |
| 📊 2.0 | Analytics dashboard (trends over time) | Aug 31 |

---

## Contributing

Found a bug? Have a feature request?

Open an issue on GitHub: [kevin-lacombe/obsidian-vault-auditor/issues](https://github.com/kevin-lacombe/obsidian-vault-auditor/issues)

---

## License

MIT © 2026 Kevin LaCombe

---

## About LaCombeAI

This skill is built by [LaCombeAI](https://lacombeai.com), a consultancy that helps small businesses use Claude and AI agents to automate operations.

**Services:**
- AI agent development
- Obsidian vault setup & automation
- Claude custom skills
- Local SEO + AI integration

**Contact:** [Book a 30-min strategy call](https://calendly.com/kevin-lacombeai/30min)

---

**Last Updated:** June 1, 2026  
**Skill Version:** 1.0.0
