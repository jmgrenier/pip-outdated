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


def print_outdated(results: list[Result], quiet: bool) -> None:
    colorama.just_fix_windows_console()

    if not results:
        print(colored("No requirements found.", "red"))
        return

    data = [["Name", "Installed", "Wanted", "Latest"]]
    for result in results:
        if row := make_row(result):
            data.append(row)

    if len(data) == 1:
        print(colored("Everything is up-to-date!", "cyan", attrs=["bold"]))
        return

    print(colored("Red = unavailable/outdated/out of version specifier", "red", attrs=["bold"]))
    print(colored("Green = updatable", "green", attrs=["bold"]))
    table = Table(data)
    print(table.table)
    if not quiet:
        sys.exit(1)
