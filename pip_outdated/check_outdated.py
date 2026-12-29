from dataclasses import dataclass, field
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from typing import TYPE_CHECKING

from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

from .verbose import verbose

if TYPE_CHECKING:
    import aiohttp
    from packaging.requirements import Requirement

type Artifact = dict[str, str | None]


@dataclass
class Result:
    requirement: Requirement
    version: Version | None
    all_versions: list[Version]

    wanted: Version | None = field(init=False)
    latest: Version | None = field(init=False)

    def __post_init__(self) -> None:
        self.latest = self.all_versions[-1] if self.all_versions else None
        self.wanted = next((v for v in reversed(self.all_versions) if v in self.requirement.specifier), None)

    @property
    def name(self) -> str:
        return self.requirement.name

    @property
    def outdated(self) -> bool:
        return self.version is None or self.version != self.wanted or self.version != self.latest


def get_local_version(name: str) -> Version | None:
    try:
        local_version = version(name)
        return Version(local_version) if local_version else None
    except PackageNotFoundError, InvalidVersion:
        return None


def _parse_upload_time(file_data: Artifact) -> datetime | None:
    value = file_data.get("upload_time_iso_8601") or file_data.get("upload_time")
    if not value:
        return None

    try:
        upload_time = datetime.fromisoformat(value.upper())
    except ValueError:
        return None
    if upload_time.tzinfo is None:
        upload_time = upload_time.replace(tzinfo=UTC)
    return upload_time.astimezone(UTC)


def _uploaded_by_cutoff(files: list[Artifact], exclude_newer: datetime) -> bool:
    for file_data in files:
        upload_time = _parse_upload_time(file_data)
        if upload_time is not None and upload_time <= exclude_newer:
            return True
    return False


async def get_pypi_versions(
    name: str, session: aiohttp.ClientSession, exclude_newer: datetime | None = None
) -> list[Version]:
    async with session.get(f"https://pypi.org/pypi/{name}/json") as res:
        res.raise_for_status()

        versions = []
        for release, files in (await res.json())["releases"].items():
            if exclude_newer is not None and not _uploaded_by_cutoff(files, exclude_newer):
                continue
            try:
                package_version = Version(release)
            except InvalidVersion:
                continue
            if package_version.is_prerelease:
                continue
            versions.append(package_version)

        versions.sort()
        return versions


async def check_outdated(
    dependency: Requirement, session: aiohttp.ClientSession, exclude_newer: datetime | None = None
) -> Result:
    if verbose():
        print(f"Checking: {dependency.name} {dependency.specifier}")
    name = canonicalize_name(dependency.name)
    current_version = get_local_version(name)
    pypi_versions = await get_pypi_versions(name, session, exclude_newer)
    return Result(dependency, current_version, pypi_versions)
