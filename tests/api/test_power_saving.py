"""Tests for PowerSavingAPI module.

Tests cover:
- set_power_saving: only-given-keys, no-field rejection, and the
  uncharacterised-write warning only when the schedule switch is supplied
  (`enable` alone is live-verified 2026-12-30)
- get_schedules: verified read
- create_schedule / update_schedule / delete_schedule: JSON bodies, URL
  construction, day-name normalisation, and no uncharacterised-write
  warning (live-verified 2026-12-03)
- Not-authenticated errors on every method
"""

import logging
from unittest.mock import AsyncMock, MagicMock

import pytest

from eero.api.power_saving import PowerSavingAPI
from eero.exceptions import EeroAuthenticationException, EeroValidationException

from .conftest import api_success_response, create_mock_response


@pytest.fixture
def power_saving_api(mock_session):
    """Create a PowerSavingAPI with mocked auth."""
    auth_api = MagicMock()
    auth_api.session = mock_session
    auth_api.get_auth_token = AsyncMock(return_value="auth_token")
    return PowerSavingAPI(auth_api)


class TestPowerSavingAPIInit:
    """Tests for PowerSavingAPI initialization."""

    def test_init_with_auth_api(self, mock_session):
        """Test initialization with AuthAPI."""
        auth_api = MagicMock()
        auth_api.session = mock_session

        api = PowerSavingAPI(auth_api)

        assert api._auth_api is auth_api


class TestPowerSavingAPISetPowerSaving:
    """Tests for set_power_saving method."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize("field", ["enable", "power_saving_schedule_enabled"])
    @pytest.mark.parametrize("value", [True, False])
    async def test_set_power_saving_sends_only_given_fields(
        self, power_saving_api, mock_session, field, value
    ):
        """Test set_power_saving PUTs only the supplied fields."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        result = await power_saving_api.set_power_saving("network_123", **{field: value})

        assert "meta" in result
        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.args[1].endswith("/2.2/networks/network_123/power_saving")
        assert call_args.kwargs["json"] == {field: value}

    @pytest.mark.asyncio
    @pytest.mark.parametrize("enable", [True, False])
    async def test_enable_alone_does_not_warn(self, power_saving_api, mock_session, caplog, enable):
        """Test the live-verified `enable` field on its own logs no warning."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.WARNING):
            await power_saving_api.set_power_saving("network_123", enable=enable)

        mock_session.request.assert_called_once()
        assert not caplog.messages

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "fields",
        [
            {"power_saving_schedule_enabled": True},
            {"power_saving_schedule_enabled": False},
            {"enable": True, "power_saving_schedule_enabled": False},
        ],
    )
    async def test_schedule_switch_warns_once(self, power_saving_api, mock_session, caplog, fields):
        """Test any call that supplies the untested schedule switch warns exactly once."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.WARNING):
            await power_saving_api.set_power_saving("network_123", **fields)

        warnings = [m for m in caplog.messages if "not been fully characterised" in m]
        assert len(warnings) == 1
        assert "set power saving for network" in warnings[0]
        assert "network_123" not in warnings[0]

    @pytest.mark.asyncio
    async def test_set_power_saving_sends_both_fields(self, power_saving_api, mock_session):
        """Test set_power_saving PUTs both fields when both are supplied."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        await power_saving_api.set_power_saving(
            "network_123", enable=True, power_saving_schedule_enabled=False
        )

        call_args = mock_session.request.call_args
        assert call_args.kwargs["json"] == {
            "enable": True,
            "power_saving_schedule_enabled": False,
        }

    @pytest.mark.asyncio
    async def test_set_power_saving_rejects_no_fields(self, power_saving_api):
        """Test set_power_saving rejects a call with no field supplied."""
        with pytest.raises(EeroValidationException):
            await power_saving_api.set_power_saving("network_123")

    @pytest.mark.asyncio
    async def test_set_power_saving_not_authenticated(self, power_saving_api):
        """Test set_power_saving raises when not authenticated."""
        power_saving_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await power_saving_api.set_power_saving("network_123", enable=True)


class TestPowerSavingAPIGetSchedules:
    """Tests for get_schedules method."""

    @pytest.mark.asyncio
    async def test_get_schedules_returns_raw_response(self, power_saving_api, mock_session):
        """Test get_schedules GETs the power_saving/schedules sub-resource."""
        expected = {"schedules": []}
        mock_session.request.return_value = create_mock_response(
            200, api_success_response(expected)
        )

        result = await power_saving_api.get_schedules("network_123")

        assert result["data"] == expected
        call_args = mock_session.request.call_args
        assert call_args.args[0] == "GET"
        assert call_args.args[1].endswith("/2.2/networks/network_123/power_saving/schedules")

    @pytest.mark.asyncio
    async def test_get_schedules_not_authenticated(self, power_saving_api):
        """Test get_schedules raises when not authenticated."""
        power_saving_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await power_saving_api.get_schedules("network_123")


class TestPowerSavingAPICreateSchedule:
    """Tests for create_schedule method."""

    @pytest.mark.asyncio
    async def test_create_schedule_sends_json(self, power_saving_api, mock_session, caplog):
        """Test create_schedule POSTs the capitalised schedule fields, with no warning."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.WARNING):
            await power_saving_api.create_schedule(
                "network_123",
                name="Overnight",
                days=["Monday", "Tuesday"],
                start_time="22:00",
                end_time="06:00",
            )

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1].endswith("/2.2/networks/network_123/power_saving/schedules")
        assert call_args.kwargs["json"] == {
            "name": "Overnight",
            "days": ["Monday", "Tuesday"],
            "start_time": "22:00",
            "end_time": "06:00",
            "enabled": True,
        }
        assert not any("not been fully characterised" in m for m in caplog.messages)

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "given, expected",
        [
            (["monday"], ["Monday"]),
            (["MONDAY", "tuesday"], ["Monday", "Tuesday"]),
            ([" sunday "], ["Sunday"]),
        ],
    )
    async def test_create_schedule_capitalises_days(
        self, power_saving_api, mock_session, given, expected
    ):
        """Any-case full day names are POSTed capitalised."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        await power_saving_api.create_schedule(
            "network_123", name="x", days=given, start_time="02:00", end_time="03:00"
        )

        assert mock_session.request.call_args.kwargs["json"]["days"] == expected

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "bad", [["mon"], ["Mon"], ["funday"], [], "Monday", None, [1], ["Monday", None]]
    )
    async def test_create_schedule_rejects_bad_days_without_a_request(
        self, power_saving_api, mock_session, bad
    ):
        """Abbreviations and non-strings are refused before any request is sent."""
        with pytest.raises(EeroValidationException):
            await power_saving_api.create_schedule(
                "network_123", name="x", days=bad, start_time="02:00", end_time="03:00"
            )

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_schedule_not_authenticated(self, power_saving_api):
        """Test create_schedule raises when not authenticated."""
        power_saving_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await power_saving_api.create_schedule(
                "network_123", name="x", days=[], start_time="00:00", end_time="01:00"
            )


class TestPowerSavingAPIUpdateSchedule:
    """Tests for update_schedule method."""

    @pytest.mark.asyncio
    async def test_update_schedule_sends_only_given_fields(
        self, power_saving_api, mock_session, caplog
    ):
        """Test update_schedule PUTs only the supplied fields, with no warning and no days key."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.WARNING):
            await power_saving_api.update_schedule("network_123", "schedule_001", enabled=False)

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.args[1].endswith(
            "/2.2/networks/network_123/power_saving/schedules/schedule_001"
        )
        assert call_args.kwargs["json"] == {"enabled": False}
        assert "days" not in call_args.kwargs["json"]
        assert not any("not been fully characterised" in m for m in caplog.messages)

    @pytest.mark.asyncio
    async def test_update_schedule_capitalises_supplied_days(self, power_saving_api, mock_session):
        """Supplied days are PUT capitalised alongside the other supplied fields."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        await power_saving_api.update_schedule(
            "network_123", "schedule_001", name="n", days=["tuesday", "SATURDAY"]
        )

        assert mock_session.request.call_args.kwargs["json"] == {
            "name": "n",
            "days": ["Tuesday", "Saturday"],
        }

    @pytest.mark.asyncio
    @pytest.mark.parametrize("bad", [["mon"], ["monday", "xyz"], [], "Monday", [1]])
    async def test_update_schedule_rejects_bad_days_without_a_request(
        self, power_saving_api, mock_session, bad
    ):
        """Bad days are refused before any request is sent."""
        with pytest.raises(EeroValidationException):
            await power_saving_api.update_schedule("network_123", "schedule_001", days=bad)

        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_schedule_rejects_no_fields(self, power_saving_api):
        """Test update_schedule rejects a call with no field supplied."""
        with pytest.raises(EeroValidationException):
            await power_saving_api.update_schedule("network_123", "schedule_001")

    @pytest.mark.asyncio
    async def test_update_schedule_not_authenticated(self, power_saving_api):
        """Test update_schedule raises when not authenticated."""
        power_saving_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await power_saving_api.update_schedule("network_123", "schedule_001", enabled=True)


class TestPowerSavingAPIDeleteSchedule:
    """Tests for delete_schedule method."""

    @pytest.mark.asyncio
    async def test_delete_schedule_sends_delete(self, power_saving_api, mock_session, caplog):
        """Test delete_schedule DELETEs the schedule sub-resource, with no warning."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.WARNING):
            await power_saving_api.delete_schedule("network_123", "schedule_001")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "DELETE"
        assert call_args.args[1].endswith(
            "/2.2/networks/network_123/power_saving/schedules/schedule_001"
        )
        assert not any("not been fully characterised" in m for m in caplog.messages)

    @pytest.mark.asyncio
    async def test_delete_schedule_not_authenticated(self, power_saving_api):
        """Test delete_schedule raises when not authenticated."""
        power_saving_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await power_saving_api.delete_schedule("network_123", "schedule_001")
