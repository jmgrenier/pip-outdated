
# pip-outdated

## Fork

### Changelog

- 1.0.1
  - Migrated to Python 3.14 and updated dependencies.
  - Fixed reporting for missing packages when the release cutoff excludes all versions.

- 1.0.0
  - Added support for reading dependencies from pyproject.toml files
  - Set default DNS resolver for aiohttp.TCPConnector for faster DNS resolution
  - Fixed SelectorEventLoop missing for win32
  - Updated project metadata management using pyproject.toml and [uv](https://github.com/astral-sh/uv)
  - Formatted code using Ruff, fully added type hints

Find outdated dependencies in your requirements.txt or setup.cfg file.
Report missing/outdated/incompatible packages with table and colors.

This tool compares the version number with the version specifier in
`requirements.txt` or `setup.cfg`. If you just want to list all
updatable package, simply use `pip list --outdated` command.

## Installation

This fork requires Python 3.14.x. Install it from the checkout in the environment whose packages you want to check.

    python -m pip install .

For development, run these commands from the checkout with uv.

    uv sync --locked
    uv run pytest
    uv run ruff check
    uv run ruff format --check
    uv run ty check
    uv run complexipy .

## Usage

In the VS Code terminal on Windows, hold **Ctrl** and click a version number to
open the project's changelog. All versions in a row share the same destination.
The CLI uses the changelog or release notes listed on PyPI, falling back to
GitHub Releases when it recognizes a repository. Packages without a matching
link and output redirected to a file keep plain version numbers.


    usage: pip-outdated [-h] [-v] [-q] [--exclude-newer <date-or-duration>]
                        [<pattern> ...]

    Find outdated dependencies in your requirements.txt, setup.cfg or
    pyproject.toml file.

    positional arguments:
      <pattern>      Read dependencies from requirements files. This option
                     accepts glob pattern. (default: ['requirements.txt',
                     'setup.cfg', 'pyproject.toml'])

    optional arguments:
      -h, --help     show this help message and exit
      -v, --verbose  Print verbose information. (default: False)
      -q, --quiet    Don't return exit code 1 if not everything is up to date.
                     (default: False)
      --exclude-newer <date-or-duration>
                     Only consider distributions uploaded by this date. Accepts
                     an RFC 3339 timestamp, a local date, or a cooldown duration
                     such as '2 weeks' or 'P14D'. (default: None)

Apply the same two-week dependency cooldown as an installer configured with
`exclude-newer = "2 weeks"`:

    pip-outdated --exclude-newer "2 weeks"

The cutoff is applied to each distribution artifact's PyPI upload timestamp.
A package version is considered available when at least one of its artifacts
was uploaded by the cutoff.

Check multiple files e.g. `test-requirements.txt` and
`dev-requirements.txt`:

    pip-outdated *-requirements.txt

Check files under `requirements` folder:

    pip-outdated requirements/*.txt

## Todos

- Add options to update the package?
- Add options to update the requirements.txt/setup.cfg file?
- Add options to list all packages? (e.g. `-g, --global`)

## Changelog

- 0.7.0 (Aug 13, 2024)
    - Change: ignore `InvalidVersion` error.
- 0.6.0 (Jan 1, 2023)
    - Bump dependencies.
    - Drop cchardet.
    - Change: fetch package version from `pip` CLI, so we can get
        package version in venv.
- 0.5.0 (Jan 12, 2022)
    - Bump dependencies.
    - Add: typehint.
- 0.4.0 (Jan 30, 2020)
    - **Breaking: bump Python to 3.7**
    - Add: request in parallel.
    - Add: `--quiet` option.
- 0.3.0 (Oct 13, 2019)
    - **Breaking: set exit code to 1 if not all good.**
    - Fix: don\'t check prereleases.
    - Add: check `setup_requires` and `extras_require` in cfg files.
- 0.2.0 (Feb 10, 2019)
    - Bump dependencies:
        - <colorama@0.4.x>
        - <packaging@19.x>
        - <requests@2.x>
        - <termcolor@1.x>
        - <terminaltables@3.x>
- 0.1.0 (May 12, 2018)
    - First release.
