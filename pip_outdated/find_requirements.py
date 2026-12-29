"""
Find requirements.
https://pip.pypa.io/en/stable/reference/pip_install/#requirements-file-format
"""

import re
import tomllib
from collections.abc import Iterable, Iterator
from itertools import chain
from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement
from setuptools.config.setupcfg import read_configuration

from .verbose import verbose


def iter_files(patterns: Iterable[str]) -> Iterator[Path]:
    """Yield files matching the given paths or glob patterns."""
    for pattern in patterns:
        path = Path(pattern)
        if path.is_file():
            yield path
        else:
            yield from Path(".").glob(pattern)


def iter_lines(path: Path) -> Iterator[str]:
    r"""Yield line from a file. Handle '#' comment and '\' continuation escape."""
    if verbose():
        print(f"Parse: {path}")
    pending = ""
    with path.open(encoding="utf-8") as file:
        for line in file:
            line = line.removesuffix("\n")
            if line.endswith("\\"):
                pending += line[:-1]
                continue
            yield re.split(r"(?:^|\s)#", pending + line, maxsplit=1)[0]
            pending = ""


def parse_cfg_file(path: Path) -> Iterator[str]:
    options = read_configuration(path, ignore_option_errors=True).get("options", {})
    yield from options.get("setup_requires", ())
    yield from options.get("install_requires", ())
    yield from chain.from_iterable(options.get("extras_require", {}).values())


def parse_pyproject_file(path: Path) -> Iterator[str]:
    with path.open("rb") as file:
        project = tomllib.load(file).get("project", {})

    yield from project.get("dependencies", ())
    yield from chain.from_iterable(project.get("optional-dependencies", {}).values())


def find_requirements(patterns: Iterable[str]) -> Iterator[Requirement]:
    for path in iter_files(patterns):
        match path.suffix:
            case ".cfg":
                lines = parse_cfg_file(path)
            case ".toml":
                lines = parse_pyproject_file(path)
            case _:
                lines = iter_lines(path)
        for line in lines:
            if requirement := parse_requirement(line):
                yield requirement


def parse_requirement(line: str) -> Requirement | None:
    # strip options
    match = re.match(r"(.*?)\s--?[a-z]", line)
    if match:
        line = match.group(1)
    try:
        return Requirement(line)
    except InvalidRequirement:
        return None
