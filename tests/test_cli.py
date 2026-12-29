import sys
from datetime import UTC, datetime
from unittest.mock import ANY, patch

import pytest
from packaging.requirements import Requirement
from packaging.version import Version

from pip_outdated import main, parse_args
from pip_outdated.check_outdated import Result
from pip_outdated.print_outdated import make_row, print_outdated


def test_parses_exclude_newer():
    args = parse_args(["--exclude-newer", "2026-07-13T12:00:00Z", "requirements.txt"])

    assert args.exclude_newer == datetime(2026, 7, 13, 12, tzinfo=UTC)
    assert args.pattern == ["requirements.txt"]


@pytest.mark.parametrize("quiet", [False, True])
def test_version_table_and_exit_code(tmp_path, capsys, monkeypatch, quiet):
    path = tmp_path / "requirements.txt"
    path.write_text("demo<3\ncurrent\n", encoding="utf-8")
    args = ["pip-outdated", str(path), "--exclude-newer", "2026-07-13T12:00:00Z"]
    if quiet:
        args.append("--quiet")
    monkeypatch.setattr(sys, "argv", args)
    monkeypatch.setenv("NO_COLOR", "1")
    with (
        patch("pip_outdated.check_outdated.version", side_effect=["1.0", "3.0"]),
        patch("pip_outdated.check_outdated.get_pypi_versions", return_value=[Version("2.0"), Version("3.0")]) as lookup,
    ):
        if quiet:
            main()
        else:
            with pytest.raises(SystemExit) as error:
                main()
            assert error.value.code == 1

    output = capsys.readouterr().out
    row = next(line for line in output.splitlines() if "demo" in line)
    assert [cell.strip() for cell in row.split("|")[1:-1]] == ["demo", "1.0", "2.0", "3.0"]
    assert "current" not in output
    assert lookup.await_count == 2
    lookup.assert_any_await("demo", ANY, datetime(2026, 7, 13, 12, tzinfo=UTC))


def test_missing_package_without_eligible_releases(monkeypatch, capsys):
    monkeypatch.setenv("NO_COLOR", "1")
    result = Result(Requirement("missing"), None, [])
    assert make_row(result) == ["missing", "None", "None", "None"]
    print_outdated([result], quiet=True)
    assert "missing" in capsys.readouterr().out


def test_up_to_date_and_empty_reports(capsys):
    print_outdated([], quiet=False)
    assert "No requirements found." in capsys.readouterr().out
    current = Result(Requirement("demo"), Version("1.0"), [Version("1.0")])
    print_outdated([current], quiet=False)
    assert "Everything is up-to-date!" in capsys.readouterr().out
