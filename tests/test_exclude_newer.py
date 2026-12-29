from datetime import UTC, datetime, timedelta

import pytest

from pip_outdated.exclude_newer import parse_exclude_newer

NOW = datetime(2026, 7, 27, 12, tzinfo=UTC)


def test_parses_rfc3339_timestamp():
    cutoff = parse_exclude_newer("2026-07-13T08:30:00-04:00", now=NOW)

    assert cutoff == datetime(2026, 7, 13, 12, 30, tzinfo=UTC)


def test_parses_local_date_at_local_midnight():
    cutoff = parse_exclude_newer("2026-07-13", now=NOW)

    expected = datetime(2026, 7, 13).astimezone(UTC)
    assert cutoff == expected


def test_parses_friendly_duration():
    cutoff = parse_exclude_newer("2 weeks", now=NOW)

    assert cutoff == NOW - timedelta(days=14)


def test_parses_iso_duration():
    cutoff = parse_exclude_newer("P14D", now=NOW)

    assert cutoff == NOW - timedelta(days=14)


def test_rejects_calendar_duration():
    with pytest.raises(ValueError, match="expected an RFC 3339"):
        parse_exclude_newer("P1M", now=NOW)


def test_rejects_timestamp_without_timezone():
    with pytest.raises(ValueError, match="must include a UTC offset"):
        parse_exclude_newer("2026-07-13T12:00:00", now=NOW)
