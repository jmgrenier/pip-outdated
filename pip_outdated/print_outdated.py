import os
import sys
from typing import TYPE_CHECKING

import colorama
from termcolor import colored
from terminaltables import AsciiTable as Table

if TYPE_CHECKING:
    from packaging.version import Version

    from .check_outdated import Result


def make_row(result: Result) -> list[str] | None:
    if not result.outdated:
        return None

    current = str(result.version)
    if result.version is None or result.version not in result.requirement.specifier:
        current = colored(current, "red", attrs=["bold"])

    def available(version: Version | None) -> str:
        if version is None:
            return colored("None", "red", attrs=["bold"])
        if result.version is not None and result.version < version:
            return colored(str(version), "green", attrs=["bold"])
        return str(version)

    return [result.name, current, available(result.wanted), available(result.latest)]


def _link_versions(table: str, results: list[Result]) -> str:
    # Add OSC 8 after terminaltables measures and pads cells, so URLs take no space.
    lines = table.splitlines()
    # The first three lines are the top border, column headings and separator.
    for index, result in enumerate(results, start=3):
        if not (url := result.changelog_url):
            continue
        cells = lines[index].split("|")
        for column, version in enumerate((result.version, result.wanted, result.latest), start=2):
            if version is None:
                continue
            label = cells[column].strip()
            cells[column] = cells[column].replace(label, f"\x1b]8;;{url}\x1b\\{label}\x1b]8;;\x1b\\")
        lines[index] = "|".join(cells)
    return "\n".join(lines)


def print_outdated(results: list[Result], quiet: bool) -> None:
    colorama.just_fix_windows_console()

    if not results:
        print(colored("No requirements found.", "red"))
        return

    data = [["Name", "Installed", "Wanted", "Latest"]]
    displayed = []
    for result in results:
        if row := make_row(result):
            data.append(row)
            displayed.append(result)

    if len(data) == 1:
        print(colored("Everything is up-to-date!", "cyan", attrs=["bold"]))
        return

    print(colored("Red = unavailable/outdated/out of version specifier", "red", attrs=["bold"]))
    print(colored("Green = updatable", "green", attrs=["bold"]))
    table = Table(data).table
    if sys.stdout.isatty() and os.getenv("TERM") != "dumb":
        table = _link_versions(table, displayed)
    print(table)
    if not quiet:
        sys.exit(1)
