"""Tests for ScheduleAPI module.

Scheduled pauses are sub-resources of a profile, created by POST to
``networks/{id}/profiles/{profile}/schedules`` and updated/deleted via their
own URL. They are readable only through the profile's ``schedule`` array
(the collection GET and per-schedule GET 404; live-verified 2026-12-01).
Tests cover:

- get_schedules (reads the profile, never the collection)
- the day-name normaliser and capitalised day constants
- create_schedule (collection URL, capitalised days, no warning)
- update_schedule (read-merge-write over the profile, full five-field body)
- delete_schedule (own URL, no warning)
- clear_profile_schedule (one profile read + N deletes)
- enable_bedtime / set_weekday_bedtime / set_weekend_bedtime (built on create_schedule)
"""

import logging
from typing import Any, Dict, List, Optional
from unittest.mock import AsyncMock, MagicMock

import pytest

from eero.api.schedule import ALL_DAYS, WEEKDAYS, WEEKEND, ScheduleAPI, _normalise_days
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroNotFoundException,
    EeroValidationException,
)

from .conftest import api_success_response, create_mock_response


@pytest.fixture
def schedule_api(mock_session):
    """Create a ScheduleAPI with mocked auth."""
    auth_api = MagicMock()
    auth_api.session = mock_session
    auth_api.get_auth_token = AsyncMock(return_value="auth_token")
    return ScheduleAPI(auth_api)


_PROFILE_PATH = "/2.2/networks/network_123/profiles/profile_001"
_PROFILE_URL = f"https://api-user.e2ro.com{_PROFILE_PATH}"
_S1_PATH = f"{_PROFILE_PATH}/schedules/s_1"
_S1_URL = f"https://api-user.e2ro.com{_S1_PATH}"
_UPDATE_OK = {"meta": {"code": 200}, "data": {"url": _PROFILE_PATH}}


def _element(path: str = _S1_PATH, **overrides: Any) -> Dict[str, Any]:
    """A schedule element as the profile's ``schedule`` array carries it."""
    element: Dict[str, Any] = {
        "url": path,
        "name": "Bedtime",
        "enabled": True,
        "days": ["Monday", "Tuesday"],
        "start": "21:00",
        "end": "07:00",
    }
    element.update(overrides)
    return element


def _profile_response(
    schedules: Optional[List[Dict[str, Any]]], meta: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """A profile envelope; ``schedules=None`` omits the ``schedule`` key."""
    data: Dict[str, Any] = {"url": _PROFILE_PATH, "name": "Kid"}
    if schedules is not None:
        data["schedule"] = schedules
    return {"meta": meta or {"code": 200}, "data": data}


def _route(mock_session, profile: Dict[str, Any], write: Optional[Dict[str, Any]] = None) -> None:
    """GET returns ``profile``; every other verb returns ``write``."""
    write_resp = write or _UPDATE_OK

    def _side_effect(method, url, **kwargs):
        return create_mock_response(200, profile if method == "GET" else write_resp)

    mock_session.request.side_effect = _side_effect


def _calls(mock_session):
    """(method, url) of every request issued, in order."""
    return [c.args[:2] for c in mock_session.request.call_args_list]


class TestScheduleAPIInit:
    """Tests for ScheduleAPI initialization."""

    def test_init_with_auth_api(self, mock_session):
        auth_api = MagicMock()
        auth_api.session = mock_session
        api = ScheduleAPI(auth_api)
        assert api._auth_api is auth_api


class TestScheduleAPIGetSchedules:
    """Tests for get_schedules method (derived from the profile resource)."""

    @pytest.mark.asyncio
    async def test_get_schedules_gets_the_profile_template_url(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, _profile_response([]))

        await schedule_api.get_schedules("network_123", "profile_001")

        assert _calls(mock_session) == [("GET", _PROFILE_URL)]

    @pytest.mark.asyncio
    async def test_get_schedules_never_requests_the_collection(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(
            200, _profile_response([_element()])
        )

        await schedule_api.get_schedules("network_123", "profile_001")

        assert mock_session.request.call_count == 1
        assert not any(url.rstrip("/").endswith("/schedules") for _, url in _calls(mock_session))

    @pytest.mark.asyncio
    async def test_get_schedules_prefers_parent_envelopes_own_url(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, _profile_response([]))
        parent = {
            "url": "/2.3/networks/network_123/profiles/profile_001",
            "resources": {"schedules": "/2.3/networks/network_123/profiles/profile_001/schedules"},
        }

        await schedule_api.get_schedules("network_123", "profile_001", parent=parent)

        assert _calls(mock_session) == [
            ("GET", "https://api-user.e2ro.com/2.3/networks/network_123/profiles/profile_001")
        ]

    @pytest.mark.asyncio
    async def test_get_schedules_returns_meta_and_the_schedule_list(
        self, schedule_api, mock_session
    ):
        elements = [_element(), _element(f"{_PROFILE_PATH}/schedules/s_2", name="Other")]
        mock_session.request.return_value = create_mock_response(
            200, _profile_response(elements, meta={"code": 200, "marker": "m"})
        )

        result = await schedule_api.get_schedules("network_123", "profile_001")

        assert result == {"meta": {"code": 200, "marker": "m"}, "data": elements}

    @pytest.mark.asyncio
    async def test_get_schedules_empty_when_schedule_key_absent(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, _profile_response(None))

        result = await schedule_api.get_schedules("network_123", "profile_001")

        assert result == {"meta": {"code": 200}, "data": []}

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "url",
        ["/2.2/networks/network_123", "/2.2/networks/network_123/profiles", "/2.2/account"],
    )
    async def test_get_schedules_refuses_a_parent_that_is_not_a_profile(
        self, schedule_api, mock_session, url
    ):
        with pytest.raises(EeroValidationException) as caught:
            await schedule_api.get_schedules("network_123", "profile_001", parent={"url": url})

        assert caught.value.field == "parent"
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_get_schedules_does_not_mutate_parent(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, _profile_response([]))
        parent = {"url": _PROFILE_PATH}

        await schedule_api.get_schedules("network_123", "profile_001", parent=parent)

        assert parent == {"url": _PROFILE_PATH}

    @pytest.mark.asyncio
    async def test_get_schedules_network_id_with_brace_does_not_break_template(
        self, schedule_api, mock_session
    ):
        """A brace-containing network id must never leak into a format template.

        `_schedules_url` used to splice `network` into an f-string that was
        then handed to `resource_url` as its `template` argument -- a
        second `str.format` call over that combined string. A network id
        containing a stray `{...}` group broke that second call with a bare
        `KeyError` instead of a clean, caller-facing error.
        """
        mock_session.request.return_value = create_mock_response(200, api_success_response([]))

        try:
            await schedule_api.get_schedules("network{evil}", "profile_001")
        except EeroValidationException:
            pass  # acceptable: cleanly rejected
        except (KeyError, ValueError) as exc:
            pytest.fail(f"brace in network id leaked into a template: {exc!r}")

    @pytest.mark.asyncio
    async def test_get_schedules_not_authenticated(self, schedule_api):
        schedule_api._auth_api.get_auth_token = AsyncMock(return_value=None)
        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await schedule_api.get_schedules("network_123", "profile_001")


class TestDayNormaliser:
    """`_normalise_days` and the capitalised day constants."""

    @pytest.mark.parametrize(
        "given, expected",
        [
            (["monday"], ["Monday"]),
            (["TUESDAY"], ["Tuesday"]),
            (["wEdNeSdAy", "Thursday"], ["Wednesday", "Thursday"]),
            (("friday", "SATURDAY"), ["Friday", "Saturday"]),
            ([" sunday "], ["Sunday"]),
        ],
    )
    def test_any_case_becomes_capitalised(self, given, expected):
        assert _normalise_days(given) == expected

    def test_order_is_preserved(self):
        assert _normalise_days(["sunday", "monday"]) == ["Sunday", "Monday"]

    @pytest.mark.parametrize(
        "bad",
        [[], (), "Monday", ["funday"], ["Monday", "funday"], [1], [None], None, 5],
        ids=[
            "empty-list",
            "empty-tuple",
            "bare-string",
            "unknown",
            "one-unknown",
            "int",
            "none-item",
            "none",
            "int-arg",
        ],
    )
    def test_invalid_input_raises(self, bad):
        with pytest.raises(EeroValidationException):
            _normalise_days(bad)

    def test_constants_are_capitalised(self):
        assert ALL_DAYS == (
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        )
        assert WEEKDAYS == ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
        assert WEEKEND == ("Saturday", "Sunday")


class TestScheduleAPICreateSchedule:
    """Tests for create_schedule method."""

    @pytest.mark.asyncio
    async def test_create_schedule_posts_to_schedules_collection(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(
            200, api_success_response({"url": "/2.2/.../schedules/s_1"})
        )

        await schedule_api.create_schedule(
            "network_123",
            "profile_001",
            name="Bedtime",
            days=["monday", "tuesday"],
            start="21:00",
            end="07:00",
        )

        method, url = mock_session.request.call_args.args[:2]
        assert method == "POST"
        assert url.endswith("networks/network_123/profiles/profile_001/schedules")
        payload = mock_session.request.call_args.kwargs["json"]
        assert payload == {
            "name": "Bedtime",
            "days": ["Monday", "Tuesday"],
            "start": "21:00",
            "end": "07:00",
            "enabled": True,
        }

    @pytest.mark.asyncio
    async def test_create_schedule_does_not_warn(self, schedule_api, mock_session, caplog):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        with caplog.at_level(logging.WARNING):
            await schedule_api.create_schedule(
                "network_123",
                "profile_001",
                name="Bedtime",
                days=["monday"],
                start="21:00",
                end="07:00",
            )

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("days", [["monday"], ["MONDAY"], ["mOnDaY"], ["Monday"]])
    async def test_create_schedule_sends_capitalised_days(self, schedule_api, mock_session, days):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await schedule_api.create_schedule(
            "network_123", "profile_001", name="x", days=days, start="21:00", end="07:00"
        )

        assert mock_session.request.call_args.kwargs["json"]["days"] == ["Monday"]

    @pytest.mark.asyncio
    async def test_create_schedule_invalid_days_raise_before_request(
        self, schedule_api, mock_session
    ):
        with pytest.raises(EeroValidationException):
            await schedule_api.create_schedule(
                "network_123", "profile_001", name="x", days=["funday"], start="21:00", end="07:00"
            )

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_schedule_not_authenticated(self, schedule_api):
        schedule_api._auth_api.get_auth_token = AsyncMock(return_value=None)
        with pytest.raises(EeroAuthenticationException):
            await schedule_api.create_schedule(
                "network_123", "profile_001", name="x", days=["Monday"], start="21:00", end="07:00"
            )


class TestScheduleAPIUpdateSchedule:
    """update_schedule is a read-merge-write over the owning profile."""

    @pytest.fixture
    def routed(self, mock_session):
        """Route GET to a profile holding one schedule element and others to the PUT reply."""
        _route(mock_session, _profile_response([_element(enabled=False)]))
        return mock_session

    @pytest.mark.asyncio
    async def test_rename_of_disabled_schedule_keeps_it_disabled(self, schedule_api, routed):
        """The #172 acceptance check."""
        await schedule_api.update_schedule(_S1_PATH, name="Renamed")

        method, url = routed.request.call_args.args[:2]
        assert (method, url) == ("PUT", _S1_URL)
        payload = routed.request.call_args.kwargs["json"]
        assert payload["enabled"] is False
        assert payload["name"] == "Renamed"

    @pytest.mark.asyncio
    async def test_missing_fields_are_filled_from_current_state(self, schedule_api, routed):
        await schedule_api.update_schedule(_S1_PATH, start="20:00")

        assert routed.request.call_args.kwargs["json"] == {
            "name": "Bedtime",
            "days": ["Monday", "Tuesday"],
            "start": "20:00",
            "end": "07:00",
            "enabled": False,
        }

    @pytest.mark.asyncio
    async def test_explicit_enabled_true_overrides_current_false(self, schedule_api, routed):
        await schedule_api.update_schedule(_S1_PATH, enabled=True)

        assert routed.request.call_args.kwargs["json"]["enabled"] is True

    @pytest.mark.asyncio
    async def test_explicit_enabled_false_overrides_current_true(self, schedule_api, mock_session):
        _route(mock_session, _profile_response([_element(enabled=True)]))

        await schedule_api.update_schedule(_S1_PATH, enabled=False)

        assert mock_session.request.call_args.kwargs["json"]["enabled"] is False

    @pytest.mark.asyncio
    async def test_days_are_normalised_in_the_body(self, schedule_api, routed):
        await schedule_api.update_schedule(_S1_PATH, days=["friday", "SATURDAY"])

        assert routed.request.call_args.kwargs["json"]["days"] == ["Friday", "Saturday"]

    @pytest.mark.asyncio
    async def test_invalid_days_raise_before_any_request(self, schedule_api, mock_session):
        with pytest.raises(EeroValidationException):
            await schedule_api.update_schedule(_S1_PATH, days=["funday"])

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_profile_get_goes_to_url_derived_by_stripping_schedule_id(
        self, schedule_api, routed
    ):
        await schedule_api.update_schedule(_S1_PATH, name="x")

        assert _calls(routed) == [("GET", _PROFILE_URL), ("PUT", _S1_URL)]

    @pytest.mark.asyncio
    async def test_absolute_url_input_matches_host_relative_element(self, schedule_api, routed):
        await schedule_api.update_schedule(_S1_URL, name="x")

        assert _calls(routed)[-1] == ("PUT", _S1_URL)
        assert routed.request.call_args.kwargs["json"]["enabled"] is False

    @pytest.mark.asyncio
    async def test_host_relative_input_matches_absolute_element(self, schedule_api, mock_session):
        _route(mock_session, _profile_response([_element(_S1_URL, enabled=False)]))

        await schedule_api.update_schedule(_S1_PATH, name="x")

        assert mock_session.request.call_args.kwargs["json"]["enabled"] is False

    @pytest.mark.asyncio
    async def test_matching_picks_the_right_element_among_several(self, schedule_api, mock_session):
        other = _element(f"{_PROFILE_PATH}/schedules/s_2", name="Other", start="01:00")
        _route(mock_session, _profile_response([other, _element(name="Mine")]))

        await schedule_api.update_schedule(_S1_PATH, end="08:00")

        payload = mock_session.request.call_args.kwargs["json"]
        assert payload["name"] == "Mine"
        assert payload["start"] == "21:00"

    @pytest.mark.asyncio
    async def test_schedule_not_in_profile_raises_not_found_and_sends_no_put(
        self, schedule_api, mock_session
    ):
        _route(
            mock_session,
            _profile_response([_element(f"{_PROFILE_PATH}/schedules/other")]),
        )

        with pytest.raises(EeroNotFoundException):
            await schedule_api.update_schedule(_S1_PATH, name="x")

        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    async def test_profile_without_schedule_array_raises_not_found_and_sends_no_put(
        self, schedule_api, mock_session
    ):
        _route(mock_session, _profile_response(None))

        with pytest.raises(EeroNotFoundException):
            await schedule_api.update_schedule(_S1_PATH, name="x")

        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize("missing", ["name", "days", "start", "end", "enabled"])
    async def test_current_schedule_missing_a_field_raises_before_put(
        self, schedule_api, mock_session, missing
    ):
        element = _element()
        del element[missing]
        _route(mock_session, _profile_response([element]))
        other = "name" if missing != "name" else "days"

        with pytest.raises(EeroAPIException) as caught:
            await schedule_api.update_schedule(_S1_PATH, **{other: _element()[other]})

        assert missing in str(caught.value)
        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize("nulled", ["name", "days", "start", "end", "enabled"])
    async def test_current_field_that_is_none_counts_as_missing(
        self, schedule_api, mock_session, nulled
    ):
        _route(mock_session, _profile_response([_element(**{nulled: None})]))
        other = "name" if nulled != "name" else "days"

        with pytest.raises(EeroAPIException) as caught:
            await schedule_api.update_schedule(_S1_PATH, **{other: _element()[other]})

        assert nulled in str(caught.value)
        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    async def test_caller_may_supply_a_field_whose_current_value_is_none(
        self, schedule_api, mock_session
    ):
        _route(mock_session, _profile_response([_element(enabled=None)]))

        await schedule_api.update_schedule(_S1_PATH, enabled=True)

        assert mock_session.request.call_args.kwargs["json"]["enabled"] is True

    @pytest.mark.asyncio
    async def test_stored_lowercase_days_are_sent_capitalised(self, schedule_api, mock_session):
        _route(mock_session, _profile_response([_element(days=["monday", "TUESDAY"])]))

        await schedule_api.update_schedule(_S1_PATH, name="x")

        assert mock_session.request.call_args.kwargs["json"]["days"] == ["Monday", "Tuesday"]

    @pytest.mark.asyncio
    async def test_element_listed_under_another_version_still_matches(
        self, schedule_api, mock_session
    ):
        listed = _element("/2.2/networks/network_123/profiles/profile_001/schedules/s_1")
        _route(mock_session, _profile_response([listed]))
        caller = "/2.3/networks/network_123/profiles/profile_001/schedules/s_1"

        await schedule_api.update_schedule(caller, name="x")

        method, url = mock_session.request.call_args.args[:2]
        assert (method, url) == ("PUT", f"https://api-user.e2ro.com{caller}")
        assert mock_session.request.call_args.kwargs["json"]["start"] == "21:00"

    @pytest.mark.asyncio
    async def test_same_schedule_id_under_another_profile_does_not_match(
        self, schedule_api, mock_session
    ):
        other = _element("/2.2/networks/network_123/profiles/other/schedules/s_1")
        _route(mock_session, _profile_response([other]))

        with pytest.raises(EeroNotFoundException):
            await schedule_api.update_schedule(_S1_PATH, name="x")

        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    async def test_caller_may_supply_the_field_the_current_schedule_lacks(
        self, schedule_api, mock_session
    ):
        element = _element()
        del element["enabled"]
        _route(mock_session, _profile_response([element]))

        await schedule_api.update_schedule(_S1_PATH, enabled=False)

        put = [c for c in mock_session.request.call_args_list if c.args[0] == "PUT"][0]
        assert put.kwargs["json"]["enabled"] is False

    @pytest.mark.asyncio
    @pytest.mark.parametrize("status", [404, 500])
    async def test_profile_read_failure_raises_and_sends_no_put(
        self, schedule_api, mock_session, status
    ):
        mock_session.request.return_value = create_mock_response(status, {"meta": {"code": status}})

        with pytest.raises(EeroAPIException):
            await schedule_api.update_schedule(_S1_PATH, name="x")

        assert [m for m, _ in _calls(mock_session)] == ["GET"]

    @pytest.mark.asyncio
    async def test_no_fields_raises_validation_error_and_sends_no_request(
        self, schedule_api, mock_session
    ):
        with pytest.raises(EeroValidationException):
            await schedule_api.update_schedule(_S1_PATH)

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_envelope_input_is_reread_fresh_not_merged_from_cache(
        self, schedule_api, mock_session
    ):
        """Only the envelope's url is used; its cached values never reach the body."""
        _route(mock_session, _profile_response([_element(name="Fresh", enabled=False)]))
        stale = _element(name="Stale", enabled=True, start="01:00", end="02:00", days=["Sunday"])

        await schedule_api.update_schedule(stale, end="08:00")

        assert _calls(mock_session)[0] == ("GET", _PROFILE_URL)
        assert mock_session.request.call_args.kwargs["json"] == {
            "name": "Fresh",
            "days": ["Monday", "Tuesday"],
            "start": "21:00",
            "end": "08:00",
            "enabled": False,
        }

    @pytest.mark.asyncio
    async def test_envelope_wrapped_in_data_is_located_by_its_url(self, schedule_api, routed):
        await schedule_api.update_schedule(
            {"meta": {"code": 200}, "data": {"url": _S1_PATH}}, name="x"
        )

        assert _calls(routed) == [("GET", _PROFILE_URL), ("PUT", _S1_URL)]

    @pytest.mark.asyncio
    async def test_update_is_live_verified_and_emits_no_warning(self, schedule_api, routed, caplog):
        """Live-verified 2026-12-03: the all-five-field PUT no longer warns."""
        with caplog.at_level(logging.WARNING, logger="eero.api.schedule"):
            await schedule_api.update_schedule(_S1_PATH, name="x")

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)

    @pytest.mark.asyncio
    async def test_warning_is_not_emitted_when_the_schedule_is_not_found(
        self, schedule_api, mock_session, caplog
    ):
        _route(mock_session, _profile_response([]))

        with caplog.at_level(logging.WARNING, logger="eero.api.schedule"):
            with pytest.raises(EeroNotFoundException):
                await schedule_api.update_schedule(_S1_PATH, name="x")

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)

    @pytest.mark.asyncio
    async def test_update_returns_the_put_response(self, schedule_api, routed):
        result = await schedule_api.update_schedule(_S1_PATH, name="x")

        assert result == _UPDATE_OK

    @pytest.mark.asyncio
    async def test_update_schedule_from_envelope_with_own_version(self, schedule_api, mock_session):
        path = "/2.3/networks/network_123/profiles/profile_001/schedules/s_1"
        _route(mock_session, _profile_response([_element(path)]))

        await schedule_api.update_schedule({"url": path, "name": "Bedtime"}, start="20:00")

        assert _calls(mock_session) == [
            ("GET", "https://api-user.e2ro.com/2.3/networks/network_123/profiles/profile_001"),
            ("PUT", f"https://api-user.e2ro.com{path}"),
        ]

    @pytest.mark.asyncio
    async def test_update_schedule_envelope_without_url_raises(self, schedule_api):
        with pytest.raises(EeroValidationException):
            await schedule_api.update_schedule({"name": "no url"}, enabled=True)

    @pytest.mark.asyncio
    async def test_update_schedule_rejects_invalid_type(self, schedule_api):
        with pytest.raises(EeroValidationException):
            await schedule_api.update_schedule(12345, enabled=True)

    @pytest.mark.asyncio
    async def test_update_schedule_not_authenticated(self, schedule_api, mock_session):
        schedule_api._auth_api.get_auth_token = AsyncMock(return_value=None)
        with pytest.raises(EeroAuthenticationException):
            await schedule_api.update_schedule(_S1_PATH, name="x")
        mock_session.request.assert_not_called()


class TestScheduleAPIDeleteSchedule:
    """Tests for delete_schedule method."""

    @pytest.mark.asyncio
    async def test_delete_schedule_deletes_own_url(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await schedule_api.delete_schedule(
            "/2.2/networks/network_123/profiles/profile_001/schedules/s_1"
        )

        method, url = mock_session.request.call_args.args[:2]
        assert method == "DELETE"
        assert url.endswith("profiles/profile_001/schedules/s_1")

    @pytest.mark.asyncio
    async def test_delete_schedule_does_not_warn(self, schedule_api, mock_session, caplog):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        with caplog.at_level(logging.WARNING):
            await schedule_api.delete_schedule(_S1_PATH)

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)


_SCHEDULE_PATH = "/2.2/networks/n1/profiles/p1/schedules/s1"
_SCHEDULE_URL = f"https://api-user.e2ro.com{_SCHEDULE_PATH}"


class TestScheduleOwnUrlConfinement:
    """A caller-supplied schedule path or URL must name a scheduled pause."""

    @pytest.fixture(params=["update", "delete"])
    def write(self, request, schedule_api, mock_session):
        """Return the write under test and its expected HTTP method.

        ``update`` first reads the owning profile, so the mock answers a GET
        with a profile holding a schedule element for whichever URL the test
        targets (matched by path, so the version segment is the caller's own).
        """
        if request.param == "update":

            def _side_effect(method, url, **kwargs):
                if method == "GET":
                    path = url.split("api-user.e2ro.com", 1)[-1]
                    element = _element(f"{path}/schedules/s1")
                    return create_mock_response(200, _profile_response([element]))
                return create_mock_response(200, {"meta": {"code": 200}})

            mock_session.request.side_effect = _side_effect
            return "PUT", lambda target: schedule_api.update_schedule(target, enabled=False)
        return "DELETE", schedule_api.delete_schedule

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "target",
        [
            "/2.2/networks/n1",
            "/2.2/networks/n1/forwards/f1",
            "/2.2/account",
            "/2.2/networks/n1/profiles/p1",
            "/2.2/networks/n1/profiles/p1/schedules",
            "/2.2/networks/n1/profiles/p1/schedules/s1/extra",
            "/2.2/networks/n1/profiles/p1/devices/s1",
            "/2.2/networks/n1/extra/profiles/p1/schedules/s1",
            "/2.2/profiles/p1/schedules/s1",
            "https://api-user.e2ro.com/2.2/networks/n1/forwards/f1",
            "https://api-user.e2ro.com/2.2/account",
            "https://api-user.e2ro.com/2.2/networks/n1/profiles/p1/schedules/s1/extra",
        ],
        ids=[
            "network",
            "forward",
            "account",
            "profile",
            "collection",
            "extra-tail",
            "other-subresource",
            "extra-head",
            "no-network",
            "forward-url",
            "account-url",
            "extra-tail-url",
        ],
    )
    async def test_other_resource_is_refused_before_transport(
        self, write, mock_session, target
    ) -> None:
        """A path or URL of another shape never reaches the transport."""
        _, call = write
        with pytest.raises(EeroValidationException) as caught:
            await call(target)
        assert caught.value.field == "schedule"
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("target", [_SCHEDULE_PATH, _SCHEDULE_URL, f"{_SCHEDULE_PATH}/"])
    async def test_schedule_path_and_url_reach_the_own_url(
        self, write, mock_session, target
    ) -> None:
        """A correctly shaped path or absolute URL is written to unchanged."""
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})
        method, call = write

        await call(target)

        sent_method, url = mock_session.request.call_args.args[:2]
        assert sent_method == method
        assert url == _SCHEDULE_URL.rstrip("/")

    @pytest.mark.asyncio
    async def test_version_of_a_schedule_path_is_the_callers_own(self, write, mock_session) -> None:
        """Confinement is to the shape, not to the default API version."""
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})
        _, call = write

        await call("/2.3/networks/n1/profiles/p1/schedules/s1")

        assert mock_session.request.call_args.args[1].endswith(
            "/2.3/networks/n1/profiles/p1/schedules/s1"
        )

    @pytest.mark.asyncio
    async def test_published_envelope_url_outside_the_family_is_refused_for_delete(
        self, schedule_api, mock_session
    ) -> None:
        """An envelope url is confined to the schedule family, like a caller path."""
        with pytest.raises(EeroValidationException) as caught:
            await schedule_api.delete_schedule({"url": "/2.4/some/other/published/shape"})

        assert caught.value.field == "schedule"
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("unwrap", [False, True], ids=["envelope", "data"])
    async def test_delete_of_a_create_response_is_refused_and_sends_nothing(
        self, schedule_api, mock_session, unwrap
    ) -> None:
        """create/update return the PROFILE envelope; deleting it must not delete the profile."""
        mock_session.request.return_value = create_mock_response(
            200, _profile_response([_element()])
        )
        created = await schedule_api.create_schedule(
            "network_123", "profile_001", name="n", days=["monday"], start="21:00", end="07:00"
        )
        mock_session.request.reset_mock()

        with pytest.raises(EeroValidationException):
            await schedule_api.delete_schedule(created["data"] if unwrap else created)

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_delete_of_a_profile_envelope_is_refused_and_sends_nothing(
        self, schedule_api, mock_session
    ) -> None:
        with pytest.raises(EeroValidationException):
            await schedule_api.delete_schedule(_profile_response([_element()])["data"])

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_still_deletes_elements_by_their_urls(
        self, schedule_api, mock_session
    ) -> None:
        """Elements carry .../schedules/{id}, so the stricter envelope check admits them."""
        mock_session.request.side_effect = [
            create_mock_response(200, _profile_response([_element()])),
            create_mock_response(200, {"meta": {"code": 200}}),
        ]

        await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert _calls(mock_session)[-1] == ("DELETE", _S1_URL)

    @pytest.mark.asyncio
    async def test_published_envelope_url_outside_the_family_is_refused_for_update(
        self, schedule_api, mock_session
    ) -> None:
        """update must derive the profile from the schedule URL, so the shape is enforced."""
        with pytest.raises(EeroValidationException) as caught:
            await schedule_api.update_schedule({"url": "/2.4/some/other/published/shape"}, name="x")

        assert caught.value.field == "schedule"
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("target", ["s1", "account", "networks", "S1", "../account"])
    async def test_bare_id_is_refused_before_transport(self, write, mock_session, target) -> None:
        """A bare id cannot name its network and profile, so it is never sent.

        In particular a one-segment endpoint name such as ``account`` must not
        reach the transport as ``/2.2/account``.
        """
        _, call = write
        with pytest.raises(EeroValidationException) as caught:
            await call(target)
        assert caught.value.field == "schedule"
        assert "bare id" in str(caught.value)
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_envelope_url_branch_is_unchanged_by_bare_id_rule(
        self, write, mock_session
    ) -> None:
        """A full envelope still resolves to its published own URL."""
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})
        _, call = write

        await call({"meta": {"code": 200}, "data": {"url": _SCHEDULE_PATH}})

        assert mock_session.request.call_args.args[1] == _SCHEDULE_URL


class TestScheduleAPIClearProfileSchedule:
    """Tests for clear_profile_schedule (one read + N deletes)."""

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_issues_one_delete_per_pause(
        self, schedule_api, mock_session
    ):
        pauses = [_element(f"{_PROFILE_PATH}/schedules/s_{i}") for i in (1, 2, 3)]
        get_response = create_mock_response(200, _profile_response(pauses))
        delete_responses = [create_mock_response(200, {"meta": {"code": 200}}) for _ in pauses]
        mock_session.request.side_effect = [get_response, *delete_responses]

        results = await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert len(results) == 3
        assert _calls(mock_session) == [
            ("GET", _PROFILE_URL),
            *[("DELETE", f"{_PROFILE_URL}/schedules/s_{i}") for i in (1, 2, 3)],
        ]

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_no_pauses_issues_no_deletes(
        self, schedule_api, mock_session
    ):
        mock_session.request.return_value = create_mock_response(200, _profile_response([]))

        results = await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert results == []
        assert _calls(mock_session) == [("GET", _PROFILE_URL)]  # only the profile read

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_never_requests_the_collection(
        self, schedule_api, mock_session
    ):
        mock_session.request.side_effect = [
            create_mock_response(200, _profile_response([_element()])),
            create_mock_response(200, {"meta": {"code": 200}}),
        ]

        await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert not any(url.rstrip("/").endswith("/schedules") for _, url in _calls(mock_session))

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_aborts_on_first_error_without_retry(
        self, schedule_api, mock_session
    ):
        pauses = [_element(f"{_PROFILE_PATH}/schedules/s_{i}") for i in (1, 2, 3)]
        mock_session.request.side_effect = [
            create_mock_response(200, _profile_response(pauses)),
            create_mock_response(200, {"meta": {"code": 200}}),
            create_mock_response(500, {"meta": {"code": 500}}),
            create_mock_response(200, {"meta": {"code": 200}}),
        ]

        with pytest.raises(EeroAPIException):
            await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert [m for m, _ in _calls(mock_session)] == ["GET", "DELETE", "DELETE"]

    @pytest.mark.asyncio
    async def test_clear_profile_schedule_does_not_warn(self, schedule_api, mock_session, caplog):
        mock_session.request.side_effect = [
            create_mock_response(200, _profile_response([_element()])),
            create_mock_response(200, {"meta": {"code": 200}}),
        ]

        with caplog.at_level(logging.WARNING):
            await schedule_api.clear_profile_schedule("network_123", "profile_001")

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)


class TestScheduleAPIBedtime:
    """Tests for enable_bedtime / set_weekday_bedtime / set_weekend_bedtime."""

    @pytest.mark.asyncio
    async def test_enable_bedtime_creates_single_pause_for_all_days(
        self, schedule_api, mock_session
    ):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await schedule_api.enable_bedtime("network_123", "profile_001", "21:00", "07:00")

        assert mock_session.request.call_count == 1
        payload = mock_session.request.call_args.kwargs["json"]
        assert payload["days"] == list(ALL_DAYS)
        assert payload["days"][0] == "Monday"
        assert payload["start"] == "21:00"
        assert payload["end"] == "07:00"

    @pytest.mark.asyncio
    async def test_set_weekday_bedtime_uses_weekdays_only(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await schedule_api.set_weekday_bedtime("network_123", "profile_001", "21:00", "07:00")

        payload = mock_session.request.call_args.kwargs["json"]
        assert payload["days"] == ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

    @pytest.mark.asyncio
    async def test_set_weekend_bedtime_uses_weekend_only(self, schedule_api, mock_session):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await schedule_api.set_weekend_bedtime("network_123", "profile_001", "21:00", "07:00")

        payload = mock_session.request.call_args.kwargs["json"]
        assert payload["days"] == ["Saturday", "Sunday"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "call",
        [
            lambda api: api.enable_bedtime("network_123", "profile_001", "21:00", "07:00"),
            lambda api: api.set_weekday_bedtime("network_123", "profile_001", "21:00", "07:00"),
            lambda api: api.set_weekend_bedtime("network_123", "profile_001", "21:00", "07:00"),
        ],
        ids=["enable", "weekday", "weekend"],
    )
    async def test_bedtime_helpers_do_not_warn(self, schedule_api, mock_session, caplog, call):
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        with caplog.at_level(logging.WARNING):
            await call(schedule_api)

        assert not any("not been fully characterised" in r.getMessage() for r in caplog.records)
