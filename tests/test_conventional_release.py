from ops_conventional_release import bump_version, parse_commit, parse_commits, render_changelog
from ops_conventional_release.cli import main


def test_parse_and_bump():
    commits = parse_commits(["fix: correct totals", "feat(api): add export"])
    assert bump_version("1.2.3", commits) == "1.3.0"
    assert bump_version("1.2.3", parse_commits(["fix: x"])) == "1.2.4"
    assert bump_version("1.2.3", parse_commits(["docs: readme"])) == "1.2.3"
    assert parse_commit("not conventional") is None


def test_breaking_major_and_footer():
    commits = parse_commits(["feat!: drop v1 API", "fix: y\n\nBREAKING CHANGE: config moved"])
    assert bump_version("2.0.0", commits) == "3.0.0"
    grouped = render_changelog("3.0.0", commits)
    assert "Breaking Changes" in grouped
    assert "config moved" in grouped


def test_changelog_sections():
    md = render_changelog(
        "1.1.0", parse_commits(["feat(ui): search", "fix: leak"]), date="2026-01-01"
    )
    assert md.startswith("## v1.1.0 - 2026-01-01")
    assert "### Features" in md and "### Bug Fixes" in md
    assert "**ui:**" in md


def test_cli(monkeypatch, capsys):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("feat: new thing\nfix: patch\n"))
    assert main(["--current", "1.0.0", "--json"]) == 0
    assert '"next": "1.1.0"' in capsys.readouterr().out
