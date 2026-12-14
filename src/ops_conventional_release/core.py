"""Conventional Commits parsing, SemVer bumping, and changelog rendering."""

from __future__ import annotations

import re
from dataclasses import dataclass

HEADER = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?:\s+(?P<subject>.+)$")
BREAKING_FOOTER = re.compile(r"^BREAKING[ -]CHANGE:\s*(.+)$", re.M)
BUMP_RANK = {"fix": 1, "feat": 2}


@dataclass(frozen=True, slots=True)
class Commit:
    type: str
    subject: str
    scope: str = ""
    breaking: bool = False
    breaking_note: str = ""
    body: str = ""
    sha: str = ""

    @property
    def bump(self):
        if self.breaking:
            return 3
        return BUMP_RANK.get(self.type, 0)

    def to_dict(self):
        return {
            "type": self.type,
            "scope": self.scope,
            "subject": self.subject,
            "breaking": self.breaking,
            "sha": self.sha,
        }

    def changelog_line(self):
        scope = f"**{self.scope}:** " if self.scope else ""
        sha = f" ({self.sha[:7]})" if self.sha else ""
        return f"- {scope}{self.subject}{sha}"


def parse_commit(message, sha=""):
    text = str(message or "").strip()
    first, _, rest = text.partition("\n")
    match = HEADER.match(first.strip())
    if not match:
        return None
    footer = BREAKING_FOOTER.search(text)
    breaking = bool(match.group("bang")) or footer is not None
    note = footer.group(1).strip() if footer else ""
    return Commit(
        type=match.group("type").lower(),
        subject=match.group("subject").strip(),
        scope=(match.group("scope") or "").strip(),
        breaking=breaking,
        breaking_note=note,
        body=rest.strip(),
        sha=str(sha),
    )


def parse_commits(messages):
    commits = []
    for item in messages:
        if isinstance(item, dict):
            commit = parse_commit(item.get("message", ""), item.get("sha", ""))
        else:
            commit = parse_commit(item)
        if commit is not None:
            commits.append(commit)
    return commits


def bump_version(current, commits):
    parts = [int(p) for p in str(current).lstrip("v").split(".")[:3]]
    while len(parts) < 3:
        parts.append(0)
    rank = max((c.bump for c in commits), default=0)
    if rank == 0:
        return ".".join(map(str, parts))
    if rank == 3:
        if parts[0] == 0:
            parts[1] += 1
            parts[2] = 0
        else:
            parts[0] += 1
            parts[1] = 0
            parts[2] = 0
    elif rank == 2:
        parts[1] += 1
        parts[2] = 0
    else:
        parts[2] += 1
    return ".".join(map(str, parts))


SECTIONS = [
    ("Breaking Changes", lambda c: c.breaking),
    ("Features", lambda c: c.type == "feat"),
    ("Bug Fixes", lambda c: c.type == "fix"),
    ("Performance", lambda c: c.type == "perf"),
    ("Other Changes", lambda c: not c.breaking and c.type not in {"feat", "fix", "perf"}),
]


def group_commits(commits):
    grouped = {}
    for title, predicate in SECTIONS:
        if title == "Breaking Changes":
            items = [c for c in commits if c.breaking]
        elif title == "Other Changes":
            seen = {id(c) for c in commits if c.breaking or c.type in {"feat", "fix", "perf"}}
            items = [c for c in commits if id(c) not in seen]
        else:
            items = [c for c in commits if predicate(c) and not c.breaking]
        if items:
            grouped[title] = items
    return grouped


def render_changelog(version, commits, date=""):
    lines = [f"## v{str(version).lstrip('v')}"]
    if date:
        lines[0] += f" - {date}"
    lines.append("")
    for title, items in group_commits(commits).items():
        lines.append(f"### {title}")
        lines.append("")
        for commit in items:
            if title == "Breaking Changes" and commit.breaking_note:
                lines.append(f"- {commit.breaking_note}")
            else:
                lines.append(commit.changelog_line())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
