import argparse
import asyncio
from collections.abc import Sequence
from datetime import datetime

from .exclude_newer import parse_exclude_newer


def _exclude_newer_argument(value: str) -> datetime:
    try:
        return parse_exclude_newer(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def parse_args(args: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="pip-outdated",
        description="Find outdated dependencies in your requirements.txt, setup.cfg or pyproject.toml file.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Print verbose information.")
    parser.add_argument(
        "-q", "--quiet", action="store_true", help="Don't return exit code 1 if not everything is up to date."
    )
    parser.add_argument(
        "--exclude-newer",
        type=_exclude_newer_argument,
        metavar="<date-or-duration>",
        help=(
            "Only consider distributions uploaded by this date. Accepts an RFC 3339 timestamp, "
            "a local date, or a cooldown duration such as '2 weeks' or 'P14D'."
        ),
    )
    parser.add_argument(
        "pattern",
        nargs="*",
        default=["requirements.txt", "setup.cfg", "pyproject.toml"],
        metavar="<pattern>",
        help="Read dependencies from files matching these glob patterns.",
    )
    return parser.parse_args(args)


def main() -> None:
    args = parse_args()
    asyncio.run(_main(args))


async def _main(args: argparse.Namespace) -> None:
    from .verbose import set_verbose

    set_verbose(args.verbose)

    from .check_outdated import check_outdated
    from .find_requirements import find_requirements
    from .print_outdated import print_outdated
    from .session import get_session

    requirements = find_requirements(args.pattern)
    async with get_session() as session:
        results = await asyncio.gather(
            *(check_outdated(requirement, session, args.exclude_newer) for requirement in requirements)
        )
    print_outdated(results, args.quiet)
