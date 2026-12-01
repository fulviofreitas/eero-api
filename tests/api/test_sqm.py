"""Tests for SqmAPI module.

Tests cover:
- Getting SQM settings (raw response, via the network's own URL)
- Setting the SQM boolean as a flat JSON body (``{"sqm": <bool>}``) with no query params
- id/path/URL polymorphism and parent-link preference
- No uncharacterised-write warning (the write is live-verified, issue #173)
"""

import logging
from unittest.mock import AsyncMock, MagicMock

import pytest

from eero.api.sqm import SqmAPI
from eero.exceptions import EeroAuthenticationException

from .conftest import api_success_response, create_mock_response


@pytest.fixture
def sqm_api(mock_session):
    """Create a SqmAPI with mocked auth."""
    auth_api = MagicMock()
    auth_api.session = mock_session
    auth_api.get_auth_token = AsyncMock(return_value="auth_token")
    return SqmAPI(auth_api)


class TestSqmAPIInit:
    """Tests for SqmAPI initialization."""

    def test_init_with_auth_api(self, mock_session):
        """Test initialization with AuthAPI."""
        auth_api = MagicMock()
        auth_api.session = mock_session

        api = SqmAPI(auth_api)

        assert api._auth_api is auth_api


class TestSqmAPIGetSettings:
    """Tests for get_sqm_settings method."""

    @pytest.mark.asyncio
    async def test_get_sqm_settings_reads_network_envelope(self, sqm_api, mock_session):
        """Test get_sqm_settings GETs the network's own URL."""
        mock_session.request.return_value = create_mock_response(
            200, api_success_response({"sqm": True})
        )

        result = await sqm_api.get_sqm_settings("network_123")

        assert result["data"]["sqm"] is True
        call_args = mock_session.request.call_args
        assert call_args.args[0] == "GET"
        assert call_args.args[1].endswith("/2.2/networks/network_123")

    @pytest.mark.asyncio
    async def test_get_sqm_settings_prefers_parent_self_url(self, sqm_api, mock_session):
        """Test get_sqm_settings uses the parent's own url over the template."""
        mock_session.request.return_value = create_mock_response(
            200, api_success_response({"sqm": True})
        )
        parent = {"url": "/2.3/networks/network_123"}

        await sqm_api.get_sqm_settings("network_123", parent=parent)

        call_args = mock_session.request.call_args
        assert call_args.args[1].endswith("/2.3/networks/network_123")

    @pytest.mark.asyncio
    async def test_get_sqm_settings_not_authenticated(self, sqm_api):
        """Test get_sqm_settings raises when not authenticated."""
        sqm_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await sqm_api.get_sqm_settings("network_123")


class TestSqmAPISetSqm:
    """Tests for set_sqm method."""

    @pytest.mark.asyncio
    @pytest.mark.parametrize("enabled", [True, False])
    async def test_set_sqm_sends_flat_json_body_with_no_params(
        self, sqm_api, mock_session, enabled
    ):
        """set_sqm PUTs {"sqm": <bool>} to the settings link, with no query params."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        result = await sqm_api.set_sqm("network_123", enabled)

        assert "meta" in result
        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.args[1].endswith("/2.2/networks/network_123/settings")
        assert call_args.kwargs["json"] == {"sqm": enabled}
        assert call_args.kwargs["json"]["sqm"] is enabled  # a real bool, not "true"/"false"
        assert call_args.kwargs.get("params") is None
        assert call_args.kwargs.get("data") is None

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("value", "expected"), [("network_123", True), (0, False)])
    async def test_set_sqm_coerces_non_bool_to_bool(self, sqm_api, mock_session, value, expected):
        """A truthy/falsy non-bool is sent as a real boolean, never as-is."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        await sqm_api.set_sqm("network_123", value)

        sent = mock_session.request.call_args.kwargs["json"]["sqm"]
        assert sent is expected

    @pytest.mark.asyncio
    async def test_set_sqm_does_not_log_uncharacterised_write_warning(
        self, sqm_api, mock_session, caplog
    ):
        """set_sqm is live-verified (issue #173), so it emits no WARNING."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )

        with caplog.at_level(logging.DEBUG):
            await sqm_api.set_sqm("network_123", True)

        assert not [r for r in caplog.records if r.levelno >= logging.WARNING]

    @pytest.mark.asyncio
    async def test_set_sqm_prefers_parent_link(self, sqm_api, mock_session):
        """Test set_sqm uses the network's published settings link over the template."""
        mock_session.request.return_value = create_mock_response(
            200, {"meta": {"code": 200}, "data": {}}
        )
        parent = {"resources": {"settings": "/2.3/networks/network_123/settings"}}

        await sqm_api.set_sqm("network_123", True, parent=parent)

        call_args = mock_session.request.call_args
        assert call_args.args[1].endswith("/2.3/networks/network_123/settings")
        assert call_args.kwargs["json"] == {"sqm": True}
        assert call_args.kwargs.get("params") is None

    @pytest.mark.asyncio
    async def test_set_sqm_not_authenticated(self, sqm_api):
        """Test set_sqm raises when not authenticated."""
        sqm_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException):
            await sqm_api.set_sqm("network_123", True)
