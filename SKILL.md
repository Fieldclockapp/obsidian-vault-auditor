# Obsidian Vault Auditor

Automated health checks for Obsidian vaults. Scans for broken links, orphan notes, stale tasks, missing frontmatter, and empty files.

## Installation

```bash
claude skills add kevin-lacombe/obsidian-vault-auditor
```

## Usage

```
/vault-audit /path/to/your/vault
```

### Example Output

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
      "line": 15
    },
    {
      "type": "orphan_note",
      "file": "Knowledge/ObsoleteIdea.md",
      "incoming_links": 0,
      "in_index": false
    },
    {
      "type": "stale_task",
      "file": "Daily/2026-05-20.md",
      "task": "Follow up with client",
      "due_date": "2026-05-15"
    }
  ]
}
```

---

## What It Checks

### 🔴 Broken Wikilinks
- `[[Note]]` references that don't exist in the vault
- Common typos: `[[Obsidian]]` vs `[[Obsidian Note]]`

### 🔴 Orphan Notes
- Notes with zero incoming links
- Not referenced in index files
- Often older content or abandoned ideas

### 🟡 Stale Tasks
- Overdue items in daily notes (past due date)
- Incomplete tasks marked with `- [ ]`

### 🟡 Missing Frontmatter
- Notes without YAML frontmatter block
- Required for AI-first vault systems

### 🟢 Empty Files
- Files with no content (common after refactoring)

---

## Use Cases

**Personal Knowledge Management:**
- Kevin uses this to maintain his 600+ note Obsidian vault
- Runs after each major refactor
- Finds 5-15 issues per scan on large vaults

**Team Knowledge Base:**
- Ensure team wiki stays healthy and linked
- Catch broken references before they cause confusion

**Vault Maintenance Automation:**
- Schedule daily audits (via `claude schedule`)
- Auto-fix common issues (orphan notes, missing frontmatter)
- Report monthly to stakeholders

---

## How It Works (For Claude Agents)

1. Agent reads vault file structure via `os.walk()`
2. Parses all `.md` files for wikilinks: `\[\[.*?\]\]`
3. Cross-references against actual note files
4. Checks frontmatter (YAML) for required fields
5. Scans tasks (lines starting with `- [ ]`) for overdue dates
6. Generates JSON report + markdown summary
7. Returns actionable findings

---

## Example: LaCombeAI Use Case

**Scenario:** Kevin manages a 250-note Obsidian vault for LaCombeAI. Every month, notes get created, moved, and deleted. Links break. Orphan notes pile up.

**Before:** Manual audit takes 30 minutes. Kevin opens Obsidian, searches for each broken reference.

**After:** 
```bash
/vault-audit ~/.obsidian-lacombe
```
Returns: 8 broken links, 3 orphan notes, 1 stale task — all with file locations and fixes.

**Result:** 5-minute health check. Kevin can now maintain vault hygiene automatically.

---

## Technical Details

- **Language:** Python 3.10+
- **Dependencies:** None (uses stdlib only)
- **Execution:** Runs locally in Claude Code environment
- **Output:** JSON (parseable) + Markdown (human-readable)
- **Performance:** 600-note vault in <2 seconds
- **Safe:** Read-only operation (no modifications without explicit approval)

---

## Advanced: Scheduled Audits

Schedule daily vault audits in Claude Code:

```bash
claude schedule "Daily vault audit" --cron "0 6 * * *" --prompt "/vault-audit /path/to/vault"
```

This runs at 6:00 AM daily, appends findings to a log file.

---

## Future Features

- Auto-fix orphan notes (relocate or delete)
- Detect stale content (notes not modified in 90+ days)
- Suggest new wikilinks based on semantic similarity
- Integration with Obsidian Data API for real-time checks

---

**Skill Author:** Kevin LaCombe (LaCombeAI)  
**Version:** 1.0  
**License:** MIT
