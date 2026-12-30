import asyncio
from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest
from aiohttp import ClientResponse, ClientSession
from packaging.version import Version

from pip_outdated.check_outdated import changelog_url, get_pypi_releases


def test_filters_versions_by_artifact_upload_time():
    cutoff = datetime(2026, 7, 14, tzinfo=UTC)
    versions, url = asyncio.run(get_pypi_releases("demo", make_session(), cutoff))
    assert url == "https://example.org/changes"

    assert versions == [Version("1.0"), Version("2.0"), Version("3.0")]


def test_preserves_existing_behavior_without_cutoff():
    versions, _ = asyncio.run(get_pypi_releases("demo", make_session()))

    assert versions == [Version("1.0"), Version("2.0"), Version("3.0"), Version("4.0"), Version("6.0")]


def make_session() -> MagicMock:
    releases = {
        "1.0": [{"upload_time_iso_8601": "2026-07-01T00:00:00Z"}],
        "2.0": [
            {"upload_time_iso_8601": "2026-07-10T00:00:00Z"},
            {"upload_time_iso_8601": "2026-07-20T00:00:00Z"},
        ],
        "3.0": [{"upload_time_iso_8601": "2026-07-14T00:00:00Z"}],
        "4.0": [{"upload_time_iso_8601": "2026-07-15T00:00:00Z"}],
        "5.0rc1": [{"upload_time_iso_8601": "2026-07-01T00:00:00Z"}],
        "not-a-version": [{"upload_time_iso_8601": "2026-07-01T00:00:00Z"}],
        "6.0": [],
    }
    response = MagicMock(spec=ClientResponse)
    response.json.return_value = {
        "releases": releases,
        "info": {"project_urls": {"Changes": "https://example.org/changes"}},
    }
    session = MagicMock(spec=ClientSession)
    session.get.return_value.__aenter__.return_value = response
    return session


@pytest.mark.parametrize(
    ("urls", "expected"),
    [
        (None, None),
        (
            {"Change Log": "https://docs.example.org/changes", "Source": "https://github.com/org/repo"},
            "https://docs.example.org/changes",
        ),
        ({"Release Notes": "https://example.org/news#v2"}, "https://example.org/news#v2"),
        ({"Repository": "https://github.com/org/repo.git/"}, "https://github.com/org/repo/releases"),
        ({"History": "https://example.org/\x1b]8;;bad"}, None),
        ({"Changes": "file:///example"}, None),
        ({"Homepage": "https://github.com.evil.example/org/repo"}, None),
    ],
)
def test_changelog_links(urls, expected):
    assert changelog_url(urls) == expected
