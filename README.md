# ops-conventional-release

Parses Conventional Commits into SemVer bumps, grouped `CHANGELOG.md` sections, and release notes.
A Python package for DevOps, observability, and release operations that runs locally, with a test suite designed to pass completely offline.

## Problem

Release versioning should follow from commit intent: breaking changes bump major, features bump minor, fixes bump patch. This tool formalizes that mapping.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Pipe commit subjects on stdin:

```bash
printf "feat(api): add export\nfix: totals\n" | ops-conventional-release --current 1.2.3
```

3. Emit JSON for CI:

```bash
printf "feat!: drop v1\n" | ops-conventional-release --current 1.2.3 --json
```

## Architecture

Headers parse as `type(scope)!: subject`; `BREAKING CHANGE:` footers also mark breaking commits. Bump precedence is breaking > feat > fix, with the 0.x rule (breaking bumps minor before 1.0). Changelog grouping puts breaking changes first, then features, fixes, performance, and other.

## Usage

```python
from ops_conventional_release import bump_version, parse_commits, render_changelog

commits = parse_commits(["feat: search"])
print(bump_version("1.0.0", commits))
print(render_changelog("1.1.0", commits))
```

CLI flags: `--current`, `--date`, and `--json`. Input is one commit per line on stdin (subjects only).

## License

Apache-2.0. See [LICENSE](LICENSE).
