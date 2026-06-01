#!/usr/bin/env python3
"""
Obsidian Vault Auditor

Scans an Obsidian vault for:
- Broken wikilinks ([[Note]] refs that don't exist)
- Orphan notes (no incoming links)
- Stale tasks (overdue items)
- Missing frontmatter
- Empty files

Usage:
    python vault_auditor.py /path/to/vault

Output:
    - JSON report (machine-readable)
    - Markdown summary (human-readable)
"""

import os
import re
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Set, Tuple


class ObsidianVaultAuditor:
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path).expanduser().resolve()
        self.all_notes: Set[str] = set()
        self.wikilinks: Dict[str, List[Tuple[str, int]]] = {}  # file -> [(link, line)]
        self.frontmatter: Dict[str, bool] = {}  # file -> has_frontmatter
        self.tasks: Dict[str, List[Tuple[str, str]]] = {}  # file -> [(task_text, due_date)]
        self.file_sizes: Dict[str, int] = {}  # file -> size in bytes

        self.issues = []

    def scan(self) -> Dict:
        """Run the full audit."""
        print(f"Scanning vault: {self.vault_path}")

        # Step 1: Collect all notes
        self._collect_notes()
        print(f"Found {len(self.all_notes)} notes")

        # Step 2: Parse each note
        self._parse_notes()

        # Step 3: Validate links
        self._validate_links()

        # Step 4: Find orphans
        self._find_orphans()

        # Step 5: Find stale tasks
        self._find_stale_tasks()

        # Step 6: Find missing frontmatter
        self._find_missing_frontmatter()

        # Step 7: Find empty files
        self._find_empty_files()

        return self._generate_report()

    def _collect_notes(self):
        """Recursively find all .md files in vault."""
        for root, dirs, files in os.walk(self.vault_path):
            # Skip hidden dirs
            dirs[:] = [d for d in dirs if not d.startswith('.')]

            for file in files:
                if file.endswith('.md'):
                    full_path = Path(root) / file
                    rel_path = full_path.relative_to(self.vault_path)
                    # Store both with and without extension for link matching
                    note_name = file[:-3]  # Remove .md
                    self.all_notes.add(str(rel_path))
                    self.all_notes.add(note_name)

    def _parse_notes(self):
        """Parse each note for wikilinks, frontmatter, tasks."""
        for root, dirs, files in os.walk(self.vault_path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]

            for file in files:
                if not file.endswith('.md'):
                    continue

                full_path = Path(root) / file
                rel_path = full_path.relative_to(self.vault_path)

                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                    self.file_sizes[str(rel_path)] = len(content)

                    # Check for frontmatter
                    has_frontmatter = content.startswith('---')
                    self.frontmatter[str(rel_path)] = has_frontmatter

                    # Find wikilinks: [[Note Name]]
                    wikilinks = []
                    for line_num, line in enumerate(content.split('\n'), 1):
                        matches = re.findall(r'\[\[([^\]]+)\]\]', line)
                        for match in matches:
                            wikilinks.append((match, line_num))
                    self.wikilinks[str(rel_path)] = wikilinks

                    # Find tasks with due dates
                    tasks = []
                    for line_num, line in enumerate(content.split('\n'), 1):
                        if re.match(r'^-\s*\[\s?\]', line):
                            # Extract due date if present (format: @YYYY-MM-DD)
                            date_match = re.search(r'@(\d{4}-\d{2}-\d{2})', line)
                            if date_match:
                                due_date = date_match.group(1)
                                tasks.append((line.strip(), due_date))
                    self.tasks[str(rel_path)] = tasks

                except Exception as e:
                    print(f"Warning: Could not read {rel_path}: {e}")

    def _validate_links(self):
        """Find broken wikilinks."""
        for file, links in self.wikilinks.items():
            for link_text, line_num in links:
                # Check if link exists as a note
                # Try exact match first, then variations
                exists = False

                # Check direct match
                if link_text in self.all_notes:
                    exists = True
                # Check with .md extension
                elif f"{link_text}.md" in self.all_notes:
                    exists = True
                # Check if it's a header anchor (format: Note#Header)
                elif '#' in link_text:
                    base_note = link_text.split('#')[0]
                    if base_note in self.all_notes or f"{base_note}.md" in self.all_notes:
                        exists = True

                if not exists:
                    self.issues.append({
                        "type": "broken_link",
                        "file": file,
                        "link": link_text,
                        "line": line_num,
                        "severity": "high",
                        "fix": f"Update link to correct note name or delete if stale"
                    })

    def _find_orphans(self):
        """Find notes with no incoming wikilinks."""
        # Build map of incoming links
        incoming_links: Dict[str, int] = {note: 0 for note in self.all_notes}

        for file, links in self.wikilinks.items():
            for link_text, _ in links:
                # Count incoming links
                if link_text in incoming_links:
                    incoming_links[link_text] += 1
                elif f"{link_text}.md" in incoming_links:
                    incoming_links[f"{link_text}.md"] += 1

        # Find notes with zero incoming links (and not in index files)
        index_files = {'index.md', 'INDEX.md', '_index.md', '00 - HUB', 'Home.md'}

        for file in self.all_notes:
            if file.endswith('.md'):
                # Skip system files
                if any(skip in file for skip in index_files):
                    continue

                if incoming_links.get(file, 0) == 0:
                    self.issues.append({
                        "type": "orphan_note",
                        "file": file,
                        "incoming_links": 0,
                        "severity": "medium",
                        "fix": "Link from an index, archive if obsolete, or delete"
                    })

    def _find_stale_tasks(self):
        """Find overdue tasks."""
        today = datetime.now().date()

        for file, tasks in self.tasks.items():
            for task_text, due_date in tasks:
                try:
                    due = datetime.strptime(due_date, '%Y-%m-%d').date()
                    if due < today:
                        self.issues.append({
                            "type": "stale_task",
                            "file": file,
                            "task": task_text[:60],  # First 60 chars
                            "due_date": due_date,
                            "days_overdue": (today - due).days,
                            "severity": "medium",
                            "fix": "Complete task or reschedule due date"
                        })
                except ValueError:
                    pass

    def _find_missing_frontmatter(self):
        """Find notes without YAML frontmatter."""
        for file, has_fm in self.frontmatter.items():
            if not has_fm and not file.startswith('.'):
                self.issues.append({
                    "type": "missing_frontmatter",
                    "file": file,
                    "severity": "low",
                    "fix": "Add YAML frontmatter block with: date, type, tags"
                })

    def _find_empty_files(self):
        """Find empty notes."""
        for file, size in self.file_sizes.items():
            if size == 0:
                self.issues.append({
                    "type": "empty_file",
                    "file": file,
                    "severity": "info",
                    "fix": "Delete or fill with content"
                })

    def _generate_report(self) -> Dict:
        """Generate JSON and markdown report."""
        # Summary
        summary = {
            "total_notes": len(self.all_notes),
            "issues_found": len(self.issues),
            "broken_links": len([i for i in self.issues if i['type'] == 'broken_link']),
            "orphan_notes": len([i for i in self.issues if i['type'] == 'orphan_note']),
            "stale_tasks": len([i for i in self.issues if i['type'] == 'stale_task']),
            "missing_frontmatter": len([i for i in self.issues if i['type'] == 'missing_frontmatter']),
            "empty_files": len([i for i in self.issues if i['type'] == 'empty_file']),
            "scanned_at": datetime.now().isoformat()
        }

        # Generate markdown report
        markdown = self._generate_markdown_report(summary)

        return {
            "summary": summary,
            "issues": self.issues,
            "markdown_report": markdown
        }

    def _generate_markdown_report(self, summary: Dict) -> str:
        """Generate human-readable markdown report."""
        md = f"""# Obsidian Vault Audit Report

**Scanned:** {summary['scanned_at']}

## Summary

- **Total notes:** {summary['total_notes']}
- **Issues found:** {summary['issues_found']}

### Issue Breakdown

- 🔴 Broken links: {summary['broken_links']}
- 🔴 Orphan notes: {summary['orphan_notes']}
- 🟡 Stale tasks: {summary['stale_tasks']}
- 🟡 Missing frontmatter: {summary['missing_frontmatter']}
- 🟢 Empty files: {summary['empty_files']}

## Issues by Type

"""

        # Group by type
        by_type = {}
        for issue in self.issues:
            issue_type = issue['type']
            if issue_type not in by_type:
                by_type[issue_type] = []
            by_type[issue_type].append(issue)

        for issue_type, issues in sorted(by_type.items()):
            md += f"### {issue_type.replace('_', ' ').title()} ({len(issues)})\n\n"
            for issue in issues[:10]:  # Show top 10
                md += f"- **{issue['file']}** — {issue.get('link', issue.get('task', ''))}\n"
            if len(issues) > 10:
                md += f"- ... and {len(issues) - 10} more\n"
            md += "\n"

        return md


def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: python vault_auditor.py /path/to/vault")
        sys.exit(1)

    vault_path = sys.argv[1]

    auditor = ObsidianVaultAuditor(vault_path)
    report = auditor.scan()

    # Output JSON
    print(json.dumps(report, indent=2))

    # Also print markdown for readability
    print("\n\n" + report['markdown_report'])


if __name__ == '__main__':
    main()
