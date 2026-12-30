"""Tests for EeroClient high-level client.

Tests cover:
- Client initialization and configuration
- Cache management and expiry
- Network ID resolution
- Context manager lifecycle
"""

import asyncio
import inspect
import logging
import time
from types import SimpleNamespace
from typing import Any, Dict
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

import eero.client as eero_client_module
from eero.api import EeroAPI
from eero.api.auth import AuthAPI
from eero.api.schedule import WEEKDAYS, WEEKEND
from eero.client import EeroClient
from eero.const import DEFAULT_USER_AGENT, LEGACY_USER_AGENT
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroException,
    EeroNetworkException,
    EeroPremiumRequiredException,
    EeroRateLimitException,
    EeroTimeoutException,
    EeroValidationException,
)

from .conftest import (
    INVALID_ENABLED,
    INVALID_NAMES,
    INVALID_OPTIONAL_NAMES,
    INVALID_PASSWORDS,
    PASSWORD_WRITES,
    VALID_NAMES,
    VALID_PASSWORDS,
    api_success_response,
    create_mock_response,
)


class TestEeroClientInit:
    """Tests for EeroClient initialization."""

    def test_default_init(self):
        """Test default initialization."""
        client = EeroClient()

        assert client._cache_timeout == 60
        assert client._api is not None
        assert client._cache is not None

    def test_init_with_custom_timeout(self):
        """Test initialization with custom cache timeout."""
        client = EeroClient(cache_timeout=120)

        assert client._cache_timeout == 120

    def test_init_with_session(self, mock_session):
        """Test initialization with existing session."""
        client = EeroClient(session=mock_session)

        assert client._api.auth._session is mock_session

    def test_init_with_cookie_file(self):
        """Test initialization with cookie file."""
        client = EeroClient(cookie_file="/path/to/cookies.json", use_keyring=False)

        assert client._api.auth._cookie_file == "/path/to/cookies.json"

    def test_init_cache_structure(self):
        """Test that cache has proper structure."""
        client = EeroClient()

        for key in ["network", "eeros", "devices", "profiles"]:
            assert client._cache[key] == {}
        # Single-entry sections are absent until something is stored in them.
        for key in ["account", "networks"]:
            assert key not in client._cache
            assert client._is_cache_valid(key) is False
            assert client._get_from_cache(key) is None

    def test_default_user_agent(self):
        """The default client sends the current-app-version User-Agent (#135)."""
        client = EeroClient()

        assert client._api.auth.user_agent == DEFAULT_USER_AGENT

    def test_custom_user_agent_reaches_auth(self):
        """A caller-supplied user_agent reaches the auth layer's requests."""
        client = EeroClient(user_agent=LEGACY_USER_AGENT)

        assert client._api.auth.user_agent == LEGACY_USER_AGENT

    def test_custom_user_agent_reaches_domain_modules(self):
        """A caller-supplied user_agent also reaches domain modules' requests.

        Domain modules (e.g. ``networks``) are constructed without an
        explicit ``user_agent``, and must inherit the one configured on
        ``auth`` -- otherwise a caller pinning the legacy string to avoid
        the API-2.3 support/forwards/routing shape drift (#135) would only
        affect login/verify/refresh, not the reads that matter.
        """
        client = EeroClient(user_agent=LEGACY_USER_AGENT)

        assert client._api.networks.user_agent == LEGACY_USER_AGENT
        assert client._api.dhcp.user_agent == LEGACY_USER_AGENT


class TestEeroClientAuthentication:
    """Tests for EeroClient authentication properties."""

    def test_is_authenticated_false_by_default(self):
        """Test that client is not authenticated by default."""
        client = EeroClient()

        assert client.is_authenticated is False

    def test_is_authenticated_delegates_to_api(self, mock_session):
        """Test that is_authenticated delegates to API."""
        client = EeroClient(session=mock_session)

        # A present session token is what makes the client authenticated.
        client._api.auth._credentials.session_id = "test_session"

        assert client.is_authenticated is True


class TestEeroClientCache:
    """Tests for EeroClient caching functionality."""

    def test_is_cache_valid_empty(self):
        """Test cache validity check with empty cache."""
        client = EeroClient()

        assert client._is_cache_valid("nonexistent") is False

    def test_is_cache_valid_fresh(self):
        """Test cache validity check with fresh data."""
        client = EeroClient(cache_timeout=60)
        client._cache["networks"] = {"data": [], "timestamp": time.monotonic()}

        assert client._is_cache_valid("networks") is True

    def test_is_cache_valid_expired(self):
        """Test cache validity check with expired data."""
        client = EeroClient(cache_timeout=60)
        client._cache["networks"] = {
            "data": [],
            "timestamp": time.monotonic() - 120,  # Expired
        }

        assert client._is_cache_valid("networks") is False

    def test_is_cache_valid_with_subkey(self):
        """Test cache validity check with subkey."""
        client = EeroClient(cache_timeout=60)
        client._cache["network"]["network_123"] = {
            "data": {},
            "timestamp": time.monotonic(),
        }

        assert client._is_cache_valid("network", "network_123") is True
        assert client._is_cache_valid("network", "network_456") is False

    def test_update_cache(self):
        """Test updating cache entry."""
        client = EeroClient()
        test_data = {"name": "Test Network"}

        client._update_cache("networks", None, test_data)

        assert client._cache["networks"]["data"] == test_data
        assert "timestamp" in client._cache["networks"]

    def test_update_cache_with_subkey(self):
        """Test updating cache entry with subkey."""
        client = EeroClient()
        test_data = {"id": "network_123", "name": "Test"}

        client._update_cache("network", "network_123", test_data)

        assert client._cache["network"]["network_123"]["data"] == test_data

    def test_get_from_cache(self):
        """Test getting data from cache."""
        client = EeroClient()
        test_data = {"name": "Test"}
        client._cache["networks"] = {"data": test_data, "timestamp": time.monotonic()}

        result = client._get_from_cache("networks")

        assert result == test_data

    def test_get_from_cache_with_subkey(self):
        """Test getting data from cache with subkey."""
        client = EeroClient()
        test_data = {"id": "network_123"}
        client._cache["network"]["network_123"] = {
            "data": test_data,
            "timestamp": time.monotonic(),
        }

        result = client._get_from_cache("network", "network_123")

        assert result == test_data

    def test_get_from_cache_missing(self):
        """Test getting data from cache when missing."""
        client = EeroClient()

        result = client._get_from_cache("nonexistent")

        assert result is None

    def test_clear_cache(self):
        """Test clearing all cache."""
        client = EeroClient()
        client._cache["networks"] = {"data": [{"id": "test"}], "timestamp": time.monotonic()}
        client._cache["network"]["network_123"] = {
            "data": {"id": "network_123"},
            "timestamp": time.monotonic(),
        }

        client.clear_cache()

        assert "networks" not in client._cache
        assert client._is_cache_valid("networks") is False
        assert client._get_from_cache("networks") is None
        assert client._cache["network"] == {}


class TestEeroClientContextManager:
    """Tests for EeroClient async context manager."""

    @pytest.mark.asyncio
    async def test_context_manager_enters_api(self, mock_session, mock_keyring):
        """Test that entering context manager enters API."""
        client = EeroClient(session=mock_session, use_keyring=True)

        # Mock the API's context manager
        client._api.__aenter__ = AsyncMock(return_value=client._api)
        client._api.__aexit__ = AsyncMock(return_value=None)

        async with client as ctx:
            assert ctx is client

        client._api.__aenter__.assert_awaited_once()
        client._api.__aexit__.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_close_delegates_to_api(self, mock_session):
        """``close()`` is delegated to the API facade."""
        client = EeroClient(session=mock_session, use_keyring=False)
        client._api.close = AsyncMock()

        await client.close()

        client._api.close.assert_awaited_once_with()

    @pytest.mark.asyncio
    async def test_close_is_idempotent_and_safe_before_entry(self, mock_session):
        """``close()`` works before entry and never closes a caller-supplied session."""
        client = EeroClient(session=mock_session, use_keyring=False)

        await client.close()
        async with client:
            pass
        await client.close()

        mock_session.close.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_client_can_be_entered_again_after_exit(self):
        """A client that created its own session reopens with a fresh one."""
        client = EeroClient(use_keyring=False)

        async with client:
            first = client._api.auth.session
        assert first.closed

        async with client:
            second = client._api.auth.session
            assert second is not first
            assert not second.closed
        assert second.closed


class TestEeroClientEnsureNetworkId:
    """Tests for _ensure_network_id method."""

    @pytest.mark.asyncio
    async def test_returns_provided_network_id(self, mock_session):
        """Test that provided network ID is returned directly."""
        client = EeroClient(session=mock_session)

        result = await client._ensure_network_id("network_123", auto_discover=False)

        assert result == "network_123"

    @pytest.mark.asyncio
    async def test_uses_preferred_network_id(self, mock_session):
        """Test that preferred network ID is used when available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "preferred_network"

        result = await client._ensure_network_id(None, auto_discover=False)

        assert result == "preferred_network"

    @pytest.mark.asyncio
    async def test_raises_without_network_id(self, mock_session):
        """Test that exception is raised when no network ID available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client._ensure_network_id(None, auto_discover=False)

    @pytest.mark.asyncio
    async def test_auto_discover_networks(self, mock_session, sample_networks_list):
        """Test auto-discovery when no network ID provided."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        # Mock networks API - returns raw response format
        raw_response = {
            "meta": {"code": 200},
            "data": {"networks": sample_networks_list},
        }
        client._api.networks.get_networks = AsyncMock(return_value=raw_response)

        result = await client._ensure_network_id(None, auto_discover=True)

        assert result == "network_123"
        client._api.networks.get_networks.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_auto_discover_coerces_int_network_id(self, mock_session):
        """An integer ``id`` in the raw response is coerced to str (#137)."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        raw_response = {
            "meta": {"code": 200},
            "data": {"networks": [{"id": 12345678, "url": "/2.2/networks/12345678"}]},
        }
        client._api.networks.get_networks = AsyncMock(return_value=raw_response)

        result = await client._ensure_network_id(None, auto_discover=True)

        assert result == "12345678"
        assert isinstance(result, str)


class TestEeroClientSetPreferredNetwork:
    """Tests for set_preferred_network and the preferred_network_id property."""

    def test_set_preferred_network_coerces_int(self, mock_session):
        """set_preferred_network stores an int id as str (#137)."""
        client = EeroClient(session=mock_session)

        client.set_preferred_network(123)

        assert client.preferred_network_id == "123"
        assert isinstance(client.preferred_network_id, str)

    def test_set_preferred_network_accepts_str(self, mock_session):
        """set_preferred_network keeps a str id unchanged."""
        client = EeroClient(session=mock_session)

        client.set_preferred_network("network_123")

        assert client.preferred_network_id == "network_123"

    @pytest.mark.asyncio
    async def test_get_networks_auto_select_coerces_int_network_id(self, mock_session):
        """get_networks() auto-selecting the first network coerces an int id (#137)."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        raw_response = {
            "meta": {"code": 200},
            "data": {"networks": [{"id": 12345678, "url": "/2.2/networks/12345678"}]},
        }
        client._api.networks.get_networks = AsyncMock(return_value=raw_response)

        await client.get_networks()

        assert client.preferred_network_id == "12345678"
        assert isinstance(client.preferred_network_id, str)


class TestEeroClientCacheIntegration:
    """Integration tests for cache behavior."""

    @pytest.mark.asyncio
    async def test_cache_timeout_respected(self, mock_session):
        """Test that cache timeout is respected."""
        # Very short timeout for testing
        client = EeroClient(session=mock_session, cache_timeout=1)

        # Populate cache
        client._update_cache("networks", None, [{"id": "test"}])
        assert client._is_cache_valid("networks") is True

        # Wait for cache to expire
        import asyncio

        await asyncio.sleep(1.1)

        assert client._is_cache_valid("networks") is False

    def test_multiple_subkey_caching(self):
        """Test caching multiple items with subkeys."""
        client = EeroClient()

        # Cache multiple networks
        client._update_cache("network", "net_1", {"name": "Network 1"})
        client._update_cache("network", "net_2", {"name": "Network 2"})
        client._update_cache("network", "net_3", {"name": "Network 3"})

        assert client._get_from_cache("network", "net_1")["name"] == "Network 1"
        assert client._get_from_cache("network", "net_2")["name"] == "Network 2"
        assert client._get_from_cache("network", "net_3")["name"] == "Network 3"

    def test_cache_independence(self):
        """Test that different cache keys are independent."""
        client = EeroClient()

        client._update_cache("networks", None, [{"id": "list"}])
        client._update_cache("network", "net_1", {"id": "single"})

        # Clear one, other should remain
        client._cache["networks"]["data"] = None

        assert client._get_from_cache("networks") is None
        assert client._get_from_cache("network", "net_1") is not None


class TestEeroClientReservationWrites:
    """Tests for reservation write wrappers on EeroClient."""

    @pytest.mark.asyncio
    async def test_create_reservation_delegates(self, mock_session):
        """Test create_reservation passes through to the API layer."""
        client = EeroClient(session=mock_session)
        payload = {"mac": "aa:bb:cc:dd:ee:ff", "ip": "192.168.1.50", "description": "nas"}
        expected = {"meta": {"code": 201}, "data": {"id": "res_1"}}
        client._api.reservations.create_reservation = AsyncMock(return_value=expected)

        result = await client.create_reservation(payload, network_id="network_123")

        assert result == expected
        client._api.reservations.create_reservation.assert_awaited_once_with("network_123", payload)

    @pytest.mark.asyncio
    async def test_create_reservation_requires_network_id(self, mock_session):
        """Test create_reservation raises when no network ID is available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.create_reservation({"mac": "aa:bb:cc:dd:ee:ff"})

    @pytest.mark.asyncio
    async def test_create_reservation_propagates_auth_error(self, mock_session):
        """Test create_reservation propagates authentication errors."""
        client = EeroClient(session=mock_session)
        client._api.reservations.create_reservation = AsyncMock(
            side_effect=EeroAuthenticationException("Not authenticated")
        )

        with pytest.raises(EeroAuthenticationException):
            await client.create_reservation({"mac": "aa:bb:cc:dd:ee:ff"}, network_id="network_123")

    @pytest.mark.asyncio
    async def test_update_reservation_delegates(self, mock_session):
        """Test update_reservation passes through to the API layer."""
        client = EeroClient(session=mock_session)
        payload = {"ip": "192.168.1.51"}
        expected = {"meta": {"code": 200}, "data": {"id": "res_1"}}
        client._api.reservations.update_reservation = AsyncMock(return_value=expected)

        result = await client.update_reservation("res_1", payload, network_id="network_123")

        assert result == expected
        client._api.reservations.update_reservation.assert_awaited_once_with(
            "res_1", payload, network="network_123"
        )

    @pytest.mark.asyncio
    async def test_update_reservation_requires_network_id(self, mock_session):
        """Test update_reservation raises when no network ID is available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.update_reservation("res_1", {"ip": "192.168.1.51"})

    @pytest.mark.asyncio
    async def test_update_reservation_propagates_auth_error(self, mock_session):
        """Test update_reservation propagates authentication errors."""
        client = EeroClient(session=mock_session)
        client._api.reservations.update_reservation = AsyncMock(
            side_effect=EeroAuthenticationException("Not authenticated")
        )

        with pytest.raises(EeroAuthenticationException):
            await client.update_reservation("res_1", {}, network_id="network_123")

    @pytest.mark.asyncio
    async def test_delete_reservation_delegates(self, mock_session):
        """Test delete_reservation passes through to the API layer."""
        client = EeroClient(session=mock_session)
        expected = {"meta": {"code": 200}, "data": {}}
        client._api.reservations.delete_reservation = AsyncMock(return_value=expected)

        result = await client.delete_reservation("res_1", network_id="network_123")

        assert result == expected
        client._api.reservations.delete_reservation.assert_awaited_once_with("network_123", "res_1")

    @pytest.mark.asyncio
    async def test_delete_reservation_requires_network_id(self, mock_session):
        """Test delete_reservation raises when no network ID is available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.delete_reservation("res_1")

    @pytest.mark.asyncio
    async def test_delete_reservation_propagates_auth_error(self, mock_session):
        """Test delete_reservation propagates authentication errors."""
        client = EeroClient(session=mock_session)
        client._api.reservations.delete_reservation = AsyncMock(
            side_effect=EeroAuthenticationException("Not authenticated")
        )

        with pytest.raises(EeroAuthenticationException):
            await client.delete_reservation("res_1", network_id="network_123")


class TestEeroClientForwardWrites:
    """Tests for port forward write wrappers on EeroClient."""

    @pytest.mark.asyncio
    async def test_create_forward_delegates(self, mock_session):
        """Test create_forward passes through to the API layer."""
        client = EeroClient(session=mock_session)
        payload = {
            "ip": "192.168.1.50",
            "protocol": "tcp",
            "port_external": 8080,
            "port_internal": 80,
            "description": "web",
        }
        expected = {"meta": {"code": 201}, "data": {"id": "fwd_1"}}
        client._api.forwards.create_forward = AsyncMock(return_value=expected)

        result = await client.create_forward(payload, network_id="network_123")

        assert result == expected
        client._api.forwards.create_forward.assert_awaited_once_with("network_123", payload)

    @pytest.mark.asyncio
    async def test_create_forward_requires_network_id(self, mock_session):
        """Test create_forward raises when no network ID is available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.create_forward({"ip": "192.168.1.50", "protocol": "tcp"})

    @pytest.mark.asyncio
    async def test_create_forward_propagates_auth_error(self, mock_session):
        """Test create_forward propagates authentication errors."""
        client = EeroClient(session=mock_session)
        client._api.forwards.create_forward = AsyncMock(
            side_effect=EeroAuthenticationException("Not authenticated")
        )

        with pytest.raises(EeroAuthenticationException):
            await client.create_forward(
                {"ip": "192.168.1.50", "protocol": "tcp"}, network_id="network_123"
            )

    @pytest.mark.asyncio
    async def test_delete_forward_delegates(self, mock_session):
        """Test delete_forward passes through to the API layer."""
        client = EeroClient(session=mock_session)
        expected = {"meta": {"code": 200}, "data": {}}
        client._api.forwards.delete_forward = AsyncMock(return_value=expected)

        result = await client.delete_forward("forward_1", network_id="network_123")

        assert result == expected
        client._api.forwards.delete_forward.assert_awaited_once_with("network_123", "forward_1")

    @pytest.mark.asyncio
    async def test_delete_forward_requires_network_id(self, mock_session):
        """Test delete_forward raises when no network ID is available."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.delete_forward("forward_1")

    @pytest.mark.asyncio
    async def test_delete_forward_propagates_auth_error(self, mock_session):
        """Test delete_forward propagates authentication errors."""
        client = EeroClient(session=mock_session)
        client._api.forwards.delete_forward = AsyncMock(
            side_effect=EeroAuthenticationException("Not authenticated")
        )

        with pytest.raises(EeroAuthenticationException):
            await client.delete_forward("forward_1", network_id="network_123")


# ========================== DNS facade ==========================


class TestEeroClientDns:
    """Tests for the EeroClient DNS wrappers.

    These cover the facade itself rather than DnsAPI: argument order across the
    delegation boundary, and cache invalidation after a write. A DnsAPI-level
    test cannot catch a dropped or transposed argument here (issue #123).
    """

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and a stubbed DNS API."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        for name in (
            "get_dns_settings",
            "set_dns_caching",
            "set_custom_dns",
            "set_custom_dns_ipv4",
            "set_custom_dns_ipv6",
            "clear_custom_dns",
            "set_dns_mode",
        ):
            setattr(client._api.dns, name, AsyncMock(return_value={"meta": {"code": 200}}))
        return client

    @pytest.mark.asyncio
    async def test_set_custom_dns_delegates_network_id_first(self, client):
        """Test network_id leads and the server list follows, not the reverse."""
        await client.set_custom_dns(["1.1.1.1", "1.0.0.1"])

        client._api.dns.set_custom_dns.assert_called_once_with(
            "network_123", ["1.1.1.1", "1.0.0.1"]
        )

    @pytest.mark.asyncio
    async def test_set_custom_dns_ipv4_delegates(self, client):
        """Test the IPv4 wrapper reaches the IPv4 method with the right order."""
        await client.set_custom_dns_ipv4(["8.8.8.8"])

        client._api.dns.set_custom_dns_ipv4.assert_called_once_with("network_123", ["8.8.8.8"])

    @pytest.mark.asyncio
    async def test_set_custom_dns_ipv6_delegates(self, client):
        """Test the IPv6 wrapper reaches the IPv6 method, not the IPv4 one."""
        await client.set_custom_dns_ipv6(["2606:4700:4700::1111"])

        client._api.dns.set_custom_dns_ipv6.assert_called_once_with(
            "network_123", ["2606:4700:4700::1111"]
        )
        client._api.dns.set_custom_dns_ipv4.assert_not_called()

    @pytest.mark.asyncio
    async def test_clear_custom_dns_forwards_family(self, client):
        """Test the family argument survives the delegation."""
        await client.clear_custom_dns(family="ipv6")

        client._api.dns.clear_custom_dns.assert_called_once_with("network_123", "ipv6")

    @pytest.mark.asyncio
    async def test_clear_custom_dns_defaults_to_both_families(self, client):
        """Test omitting family clears both."""
        await client.clear_custom_dns()

        client._api.dns.clear_custom_dns.assert_called_once_with("network_123", None)

    @pytest.mark.asyncio
    async def test_set_dns_caching_delegates(self, client):
        """Test the enabled flag is not transposed with network_id."""
        await client.set_dns_caching(True)

        client._api.dns.set_dns_caching.assert_called_once_with("network_123", True)

    @pytest.mark.asyncio
    async def test_set_dns_mode_delegates(self, client):
        """Test mode and servers arrive in the documented order."""
        await client.set_dns_mode("custom", ["9.9.9.9"])

        client._api.dns.set_dns_mode.assert_called_once_with("network_123", "custom", ["9.9.9.9"])

    @pytest.mark.asyncio
    async def test_explicit_network_id_overrides_preferred(self, client):
        """Test an explicit network_id wins over the preferred network."""
        await client.set_custom_dns(["1.1.1.1"], network_id="network_999")

        client._api.dns.set_custom_dns.assert_called_once_with("network_999", ["1.1.1.1"])

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "call",
        [
            lambda c: c.set_custom_dns(["1.1.1.1"]),
            lambda c: c.set_custom_dns_ipv4(["1.1.1.1"]),
            lambda c: c.set_custom_dns_ipv6(["2606:4700:4700::1111"]),
            lambda c: c.clear_custom_dns(),
            lambda c: c.set_dns_caching(True),
            lambda c: c.set_dns_mode("auto"),
        ],
    )
    async def test_writes_invalidate_the_network_cache(self, client, call):
        """Test every DNS write evicts the cached network snapshot.

        DNS settings live inside the network resource, so a stale snapshot would
        report pre-write state for up to the cache TTL.
        """
        client._cache["network"]["network_123"] = {
            "data": {"dns": {"mode": "custom"}},
            "timestamp": time.monotonic(),
        }

        await call(client)

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_write_leaves_other_networks_cached(self, client):
        """Test invalidation is scoped to the network being written."""
        for net in ("network_123", "network_456"):
            client._cache["network"][net] = {"data": {}, "timestamp": time.monotonic()}

        await client.set_custom_dns(["1.1.1.1"])

        assert "network_123" not in client._cache["network"]
        assert "network_456" in client._cache["network"]

    @pytest.mark.asyncio
    async def test_invalidation_is_safe_when_nothing_cached(self, client):
        """Test writing with a cold cache does not raise."""
        client._cache["network"].pop("network_123", None)

        await client.set_custom_dns(["1.1.1.1"])

        client._api.dns.set_custom_dns.assert_called_once()

    @pytest.mark.asyncio
    async def test_reads_do_not_invalidate_the_cache(self, client):
        """Test get_dns_settings leaves the cached snapshot alone."""
        client._cache["network"]["network_123"] = {"data": {}, "timestamp": time.monotonic()}

        await client.get_dns_settings()

        assert "network_123" in client._cache["network"]

    @pytest.mark.asyncio
    async def test_requires_network_id(self, mock_session):
        """Test a DNS write with no network available raises rather than guessing."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.set_custom_dns(["1.1.1.1"])

    @pytest.mark.asyncio
    async def test_propagates_validation_error(self, client):
        """Test validation errors from DnsAPI are not swallowed by the facade."""
        client._api.dns.set_custom_dns = AsyncMock(
            side_effect=EeroValidationException("dns_servers", "bad")
        )

        with pytest.raises(EeroValidationException):
            await client.set_custom_dns(["nope"])

    @pytest.mark.asyncio
    async def test_failed_write_does_not_invalidate_cache(self, client):
        """Test a raising write leaves the cache intact.

        Evicting on failure would force a needless refetch of state that never
        changed.
        """
        client._cache["network"]["network_123"] = {"data": {}, "timestamp": time.monotonic()}
        client._api.dns.set_custom_dns = AsyncMock(
            side_effect=EeroValidationException("dns_servers", "bad")
        )

        with pytest.raises(EeroValidationException):
            await client.set_custom_dns(["nope"])

        assert "network_123" in client._cache["network"]


class TestEeroClientCoreOptions:
    """Tests for the keyword-only core transport options forwarded to AuthAPI."""

    def test_defaults_forwarded_to_auth_api(self):
        """Test the default option values reach AuthAPI unchanged."""
        client = EeroClient()

        assert client._api.auth._send_legacy_cookie is True
        assert client._api.auth._accept_language == "en-US"
        assert client._api.auth._get_retries == 0

    def test_custom_values_forwarded_to_auth_api(self):
        """Test explicit option values reach AuthAPI unchanged."""
        client = EeroClient(
            send_legacy_cookie=False,
            accept_language="fr-FR",
            get_retries=3,
        )

        assert client._api.auth._send_legacy_cookie is False
        assert client._api.auth._accept_language == "fr-FR"
        assert client._api.auth._get_retries == 3


class TestEeroClientDataUsage:
    """Tests for the EeroClient data-usage wrappers.

    These cover the facade's delegation boundary (network resolution, argument
    forwarding, and cache behaviour) rather than DataUsageAPI itself.
    """

    START = "2026-07-01T00:00:00Z"
    END = "2026-07-02T00:00:00Z"

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and a stubbed DataUsageAPI."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        for name in (
            "get_data_usage",
            "get_breakdown",
            "get_devices_usage",
            "get_device_usage",
            "get_eeros_summary",
            "get_eero_usage",
            "get_profile_usage",
            "get_unprofiled_devices",
            "get_unprofiled_summary",
            "get_report_settings",
            "set_report_settings",
        ):
            setattr(
                client._api.data_usage,
                name,
                AsyncMock(return_value={"meta": {"code": 200}, "data": {}}),
            )
        return client

    @pytest.mark.asyncio
    async def test_get_data_usage_resolves_network_and_forwards_args(self, client):
        """Test network_id resolution and pass-through of the raw envelope."""
        result = await client.get_data_usage(start=self.START, end=self.END, cadence="daily")

        assert result == {"meta": {"code": 200}, "data": {}}
        client._api.data_usage.get_data_usage.assert_called_once_with(
            "network_123",
            start=self.START,
            end=self.END,
            cadence="daily",
            timezone=None,
            timeout=None,
        )

    @pytest.mark.asyncio
    async def test_get_device_data_usage_forwards_device_mac(self, client):
        """Test the device MAC leads the domain call's positional args."""
        await client.get_device_data_usage(
            "device_mac_aa", start=self.START, end=self.END, cadence="hourly"
        )

        client._api.data_usage.get_device_usage.assert_called_once_with(
            "network_123",
            "device_mac_aa",
            start=self.START,
            end=self.END,
            cadence="hourly",
            timezone=None,
            timeout=None,
        )

    @pytest.mark.asyncio
    async def test_get_eero_data_usage_forwards_eero_id(self, client):
        """Test the eero ID reaches the domain call."""
        await client.get_eero_data_usage("eero_1", start=self.START, end=self.END, cadence="daily")

        client._api.data_usage.get_eero_usage.assert_called_once_with(
            "network_123",
            "eero_1",
            start=self.START,
            end=self.END,
            cadence="daily",
            timezone=None,
            timeout=None,
        )

    @pytest.mark.asyncio
    async def test_get_profile_data_usage_forwards_profile_id(self, client):
        """Test the profile ID reaches the domain call."""
        await client.get_profile_data_usage(
            "profile_1", start=self.START, end=self.END, cadence="daily"
        )

        client._api.data_usage.get_profile_usage.assert_called_once_with(
            "network_123",
            "profile_1",
            start=self.START,
            end=self.END,
            cadence="daily",
            timezone=None,
            timeout=None,
        )

    @pytest.mark.asyncio
    async def test_get_devices_data_usage_forwards_profile_id(self, client):
        """Test the optional profile_id filter reaches the domain call."""
        await client.get_devices_data_usage(
            start=self.START, end=self.END, profile_id="profile_abc"
        )

        client._api.data_usage.get_devices_usage.assert_called_once_with(
            "network_123",
            start=self.START,
            end=self.END,
            cadence=None,
            timezone=None,
            profile_id="profile_abc",
            timeout=None,
        )

    @pytest.mark.asyncio
    async def test_get_data_usage_forwards_supplied_timeout(self, client):
        """Test a supplied per-call timeout reaches the domain call unchanged."""
        timeout = aiohttp.ClientTimeout(total=120, sock_read=60)

        await client.get_data_usage(
            start=self.START, end=self.END, cadence="daily", timeout=timeout
        )

        forwarded = client._api.data_usage.get_data_usage.call_args.kwargs["timeout"]
        assert forwarded is timeout

    @pytest.mark.parametrize(
        ("method", "domain_method", "positional"),
        [
            ("get_data_usage", "get_data_usage", ()),
            ("get_data_usage_breakdown", "get_breakdown", ()),
            ("get_devices_data_usage", "get_devices_usage", ()),
            ("get_device_data_usage", "get_device_usage", ("device_mac_aa",)),
            ("get_eeros_data_usage_summary", "get_eeros_summary", ()),
            ("get_eero_data_usage", "get_eero_usage", ("eero_1",)),
            ("get_profile_data_usage", "get_profile_usage", ("profile_1",)),
            ("get_unprofiled_devices_data_usage", "get_unprofiled_devices", ()),
            ("get_unprofiled_data_usage_summary", "get_unprofiled_summary", ()),
        ],
    )
    @pytest.mark.asyncio
    async def test_every_data_usage_read_threads_the_timeout(
        self, client, method, domain_method, positional
    ):
        """Test each wrapper forwards the timeout it is given, and None by default."""
        timeout = aiohttp.ClientTimeout(total=120)
        read = getattr(client, method)
        domain_call = getattr(client._api.data_usage, domain_method)

        await read(*positional, start=self.START, end=self.END, cadence="daily", timeout=timeout)
        await read(*positional, start=self.START, end=self.END, cadence="daily")

        supplied, default = domain_call.call_args_list
        assert supplied.kwargs["timeout"] is timeout
        assert default.kwargs["timeout"] is None

    @pytest.mark.asyncio
    async def test_data_usage_reads_are_not_cached(self, client):
        """Test consecutive reads always call through, never serve a cached copy.

        The data-usage family is time-windowed, so caching it would silently
        serve stale or mismatched windows.
        """
        await client.get_data_usage(start=self.START, end=self.END, cadence="daily")
        await client.get_data_usage(start=self.START, end=self.END, cadence="daily")

        assert client._api.data_usage.get_data_usage.await_count == 2

    @pytest.mark.asyncio
    async def test_set_report_settings_forwards_args_and_invalidates_cache(self, client):
        """Test the write forwards cadence/notification_day and drops the network cache."""
        client._cache["network"]["network_123"] = {"data": {}, "timestamp": time.monotonic()}

        await client.set_data_usage_report_settings(cadence="daily", notification_day="monday")

        client._api.data_usage.set_report_settings.assert_called_once_with(
            "network_123", cadence="daily", notification_day="monday"
        )
        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_get_report_settings_delegates(self, client):
        """Test the read wrapper resolves the network and delegates."""
        await client.get_data_usage_report_settings()

        client._api.data_usage.get_report_settings.assert_called_once_with("network_123")

    @pytest.mark.asyncio
    async def test_requires_network_id(self, mock_session):
        """Test a data-usage read with no network available raises."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.get_data_usage(start=self.START, end=self.END, cadence="daily")


class TestEeroClientOuicheck:
    """Tests for the EeroClient OUI check wrapper."""

    @pytest.mark.asyncio
    async def test_get_ouicheck_resolves_network_and_forwards_args(self, mock_session):
        """Test network_id resolution and serial/version pass-through."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        client._api.ouicheck.get_ouicheck = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {}}
        )

        result = await client.get_ouicheck(serial="serial_example", version="1.0.0-example")

        assert result == {"meta": {"code": 200}, "data": {}}
        client._api.ouicheck.get_ouicheck.assert_called_once_with(
            "network_123", serial="serial_example", version="1.0.0-example"
        )

    @pytest.mark.asyncio
    async def test_requires_network_id(self, mock_session):
        """Test an OUI check with no network available raises."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await client.get_ouicheck(serial="serial_example", version="1.0.0-example")


# ========================== Domain-call signature binding ==========================
#
# Phase 3 facade rebuild: every wrapper on EeroClient forwards to a domain
# method on EeroAPI. This table is the single source of truth for what each
# wrapper forwards -- (dotted attribute path on a real EeroAPI instance,
# positional args, keyword args) -- as it would be called with a fresh
# cached parent envelope available. `inspect.signature(...).bind(...)`
# against the REAL domain method catches a wrapper calling a method that no
# longer exists, or with the wrong arity/keyword names, independent of any
# mocking elsewhere in this file.

_PLACEHOLDER_PARENT: Dict[str, Any] = {"meta": {"code": 200}, "data": {}}

#: (dotted attribute path under EeroAPI, positional args, keyword args)
DOMAIN_CALL_SHAPES = [
    # eeros
    ("eeros.get_eeros", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.get_eero", ("net", "eero"), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.reboot_eero", ("net", "eero"), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.get_led_status", ("net", "eero"), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.set_led", ("net", "eero", True), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.set_led_brightness", ("net", "eero", 50), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.set_location", ("net", "eero", "loc"), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.get_nightlight", ("net", "eero"), {"parent": _PLACEHOLDER_PARENT}),
    (
        "eeros.set_nightlight",
        ("net", "eero"),
        {
            "enabled": True,
            "brightness_percentage": 50,
            "schedule": {},
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    ("eeros.get_connections", ("net", "eero"), {"parent": _PLACEHOLDER_PARENT}),
    # networks
    ("networks.get_networks", (), {}),
    ("networks.get_network", ("net",), {}),
    ("networks.get_premium_status", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("networks.set_network_name", ("net", "name"), {"parent": _PLACEHOLDER_PARENT}),
    ("networks.set_network_password", ("net", "pwd"), {"parent": _PLACEHOLDER_PARENT}),
    ("networks.clear_network_password", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("networks.get_guest_network", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "networks.set_guest_network",
        ("net",),
        {"enabled": True, "name": None, "parent": _PLACEHOLDER_PARENT},
    ),
    ("networks.set_guest_password", ("net", "pwd"), {}),
    ("networks.clear_guest_password", ("net",), {}),
    ("networks.run_speed_test", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("networks.reboot_network", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "networks.get_speed_tests",
        ("net",),
        {
            "limit": None,
            "start_time": None,
            "end_time": None,
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    # devices
    (
        "devices.get_devices",
        ("net",),
        {"thread": None, "proxied_node": None, "parent": _PLACEHOLDER_PARENT},
    ),
    ("devices.get_device", ("net", "dev"), {}),
    ("devices.set_device_nickname", ("net", "dev", "nick"), {}),
    ("devices.block_device", ("net", "dev"), {}),
    ("devices.unblock_device", ("net", "dev"), {}),
    ("devices.pause_device", ("net", "dev", True), {}),
    (
        "devices.update_device_via_link",
        ("net", "dev"),
        {
            "nickname": None,
            "paused": None,
            "profile": None,
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    ("devices.set_device_type", ("net", "dev", "type"), {}),
    ("devices.get_device_labels", ("net", "dev"), {}),
    (
        "devices.set_device_labels",
        ("net", "dev"),
        {
            "make_label": None,
            "model_label": None,
            "version_label": None,
            "type_label": None,
        },
    ),
    # profiles
    ("profiles.get_profiles", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("profiles.get_profile", ("net", "prof"), {}),
    ("profiles.pause_profile", ("net", "prof", True), {}),
    (
        "profiles.create_profile",
        ("net", "name"),
        {"devices": None, "paused": None, "parent": _PLACEHOLDER_PARENT},
    ),
    ("profiles.rename_profile", ("net", "prof", "name"), {}),
    ("profiles.delete_profile", ("net", "prof"), {}),
    ("profiles.get_profile_devices", ("net", "prof"), {}),
    ("profiles.set_profile_devices", ("net", "prof", []), {}),
    # diagnostics
    ("diagnostics.get_diagnostics", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "diagnostics.run_diagnostics",
        ("net",),
        {"device": None, "symptom": None, "parent": _PLACEHOLDER_PARENT},
    ),
    # insights
    (
        "insights.get_insights",
        ("net",),
        {"start": "s", "end": "e", "insight_type": "t", "cadence": "daily"},
    ),
    (
        "insights.get_devices_insights",
        ("net",),
        {
            "start": "s",
            "end": "e",
            "cadence": "daily",
            "insight_type": "t",
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    (
        "insights.get_device_insights",
        ("net", "dev"),
        {"start": "s", "end": "e", "cadence": "daily", "insight_type": "t"},
    ),
    (
        "insights.get_profiles_insights",
        ("net",),
        {
            "start": "s",
            "end": "e",
            "cadence": "daily",
            "insight_type": "t",
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    (
        "insights.get_profile_insights",
        ("net", "prof"),
        {"start": "s", "end": "e", "cadence": "daily", "insight_type": "t"},
    ),
    (
        "insights.get_profile_devices_insights",
        ("net", "prof"),
        {"start": "s", "end": "e", "cadence": "daily", "insight_type": "t"},
    ),
    # routing / thread / support / blacklist
    ("routing.get_routing", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("thread.get_thread", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("thread.set_thread_enabled", ("net", True), {}),
    (
        "thread.update_thread",
        ("net",),
        {"thread_enable": None, "enable_credential_syncing": None},
    ),
    ("thread.regenerate_thread_credentials", ("net",), {}),
    ("support.get_support", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("support.request_support", ("net", {}), {"parent": _PLACEHOLDER_PARENT}),
    ("blacklist.get_blacklist", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("blacklist.add_to_blacklist", ("net", "mac"), {"parent": _PLACEHOLDER_PARENT}),
    ("blacklist.remove_from_blacklist", ("net", "mac"), {"parent": _PLACEHOLDER_PARENT}),
    # burst reporters
    ("burst_reporters.create_burst_reporter", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    # reservations / forwards
    ("reservations.get_reservations", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("reservations.create_reservation", ("net", {}), {"parent": _PLACEHOLDER_PARENT}),
    ("reservations.update_reservation", ("res", {}), {"network": "net"}),
    ("reservations.delete_reservation", ("net", "res"), {"delete_forwards": True}),
    ("forwards.get_forwards", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("forwards.create_forward", ("net", {}), {"parent": _PLACEHOLDER_PARENT}),
    ("forwards.update_forward", ("fwd", {}), {"network": "net"}),
    ("forwards.delete_forward", ("net", "fwd"), {}),
    # transfer
    ("transfer.get_transfer_stats", ("net", None), {"parent": _PLACEHOLDER_PARENT}),
    # data usage
    (
        "data_usage.get_data_usage",
        ("net",),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    (
        "data_usage.get_breakdown",
        ("net",),
        {"start": "s", "end": "e", "cadence": None, "timezone": None},
    ),
    (
        "data_usage.get_devices_usage",
        ("net",),
        {"start": "s", "end": "e", "cadence": None, "timezone": None, "profile_id": None},
    ),
    (
        "data_usage.get_device_usage",
        ("net", "mac"),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    (
        "data_usage.get_eeros_usage",
        ("net",),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None, "timeout": None},
    ),
    (
        "data_usage.get_eeros_summary",
        ("net",),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    (
        "data_usage.get_eero_usage",
        ("net", "eero"),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    (
        "data_usage.get_profile_usage",
        ("net", "prof"),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    (
        "data_usage.get_unprofiled_devices",
        ("net",),
        {"start": "s", "end": "e", "cadence": None, "timezone": None},
    ),
    (
        "data_usage.get_unprofiled_summary",
        ("net",),
        {"start": "s", "end": "e", "cadence": "daily", "timezone": None},
    ),
    ("data_usage.get_report_settings", ("net",), {}),
    (
        "data_usage.set_report_settings",
        ("net",),
        {"cadence": "daily", "notification_day": "monday"},
    ),
    # ac_compat / ouicheck / updates
    ("ac_compat.get_ac_compat", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "ouicheck.get_ouicheck",
        ("net",),
        {"serial": "s", "version": "v", "parent": _PLACEHOLDER_PARENT},
    ),
    ("updates.get_updates", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("updates.apply_update", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    # backup
    ("backup.get_backup_internet", ("net",), {}),
    ("backup.set_backup_internet", ("net", True), {}),
    ("backup.get_cellular_backup_usage", ("net",), {}),
    ("backup.get_cellular_backup_events", ("net",), {}),
    # schedule
    ("schedule.get_schedules", ("net", "prof"), {}),
    (
        "schedule.create_schedule",
        ("net", "prof"),
        {"name": "n", "days": [], "start": "s", "end": "e", "enabled": True},
    ),
    (
        "schedule.update_schedule",
        ({},),
        {"name": None, "days": None, "start": None, "end": None, "enabled": None},
    ),
    ("schedule.delete_schedule", ({},), {}),
    ("schedule.clear_profile_schedule", ("net", "prof"), {}),
    ("schedule.enable_bedtime", ("net", "prof", "s", "e", None), {}),
    ("schedule.set_weekday_bedtime", ("net", "prof", "s", "e"), {"parent": _PLACEHOLDER_PARENT}),
    ("schedule.set_weekend_bedtime", ("net", "prof", "s", "e"), {"parent": _PLACEHOLDER_PARENT}),
    # dns
    ("dns.get_dns_settings", ("net",), {}),
    ("dns.set_dns_caching", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("dns.set_custom_dns", ("net", []), {"parent": _PLACEHOLDER_PARENT}),
    ("dns.set_custom_dns_ipv4", ("net", []), {"parent": _PLACEHOLDER_PARENT}),
    ("dns.set_custom_dns_ipv6", ("net", []), {"parent": _PLACEHOLDER_PARENT}),
    ("dns.clear_custom_dns", ("net", None), {"parent": _PLACEHOLDER_PARENT}),
    ("dns.set_dns_mode", ("net", "auto", None), {"parent": _PLACEHOLDER_PARENT}),
    # sqm
    ("sqm.get_sqm_settings", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("sqm.set_sqm", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    # security
    ("security.get_security_settings", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_wpa3", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_band_steering", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_upnp", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_ipv6", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_ipv6_upstream", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    (
        "security.configure_security",
        ("net",),
        {
            "wpa3": None,
            "band_steering": None,
            "upnp": None,
            "ipv6": None,
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    # dns policies
    (
        "dns_policies.set_network_ad_block",
        ("net", True),
        {"profiles": None, "parent": _PLACEHOLDER_PARENT},
    ),
    ("dns_policies.set_network_block_malware", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
]


class TestDomainCallSignatureBinding:
    """Every EeroClient wrapper's forwarded call binds against the real domain method.

    This guards against a wrapper calling a method that no longer exists, or
    calling an existing method with the wrong arity or keyword names -- a
    class of bug a mocked ``assert_called_with`` test cannot catch, because
    the mock never validates against the real signature.
    """

    @pytest.fixture
    def api(self) -> EeroAPI:
        """A real (unauthenticated, no I/O) EeroAPI instance to inspect."""
        return EeroAPI()

    @pytest.mark.parametrize("dotted_path, args, kwargs", DOMAIN_CALL_SHAPES)
    def test_forwarded_call_binds_to_real_domain_signature(self, api, dotted_path, args, kwargs):
        """Test the wrapper's forwarded (args, kwargs) shape binds to the live method."""
        *attr_path, method_name = dotted_path.split(".")
        target = api
        for attr in attr_path:
            target = getattr(target, attr)
        method = getattr(target, method_name)

        sig = inspect.signature(method)
        sig.bind(*args, **kwargs)  # raises TypeError on any mismatch

    def test_shape_table_covers_every_domain_module_used_by_the_client(self, api):
        """Test the table above touches every domain API the client delegates to."""
        exercised = {shape[0].split(".")[0] for shape in DOMAIN_CALL_SHAPES}
        expected = {
            "eeros",
            "networks",
            "devices",
            "profiles",
            "diagnostics",
            "insights",
            "routing",
            "thread",
            "support",
            "blacklist",
            "reservations",
            "forwards",
            "transfer",
            "data_usage",
            "ac_compat",
            "ouicheck",
            "updates",
            "backup",
            "schedule",
            "dns",
            "sqm",
            "security",
            "burst_reporters",
            "dns_policies",
        }
        assert expected <= exercised


# ========================== Removed wrappers stay removed ==========================


class TestRemovedWrappersAreAbsent:
    """Wrappers for domain methods that no longer exist must not reappear.

    Each of these was removed because the underlying domain method was
    deleted, renamed, or had its request shape changed incompatibly during
    the v2.0 raw-response migration.
    """

    @pytest.mark.parametrize(
        "name",
        [
            # SQM: bandwidth/mode/auto variants never existed as real fields.
            "set_sqm_enabled",
            "configure_sqm",
            # Backup: renamed/replaced by the backup-internet family.
            "get_backup_network",
            "get_backup_status",
            "set_backup_network",
            "configure_backup_network",
            # Profiles: content-filter/block-list/blocked-applications were
            # never real profile fields (silent no-ops).
            "get_blocked_applications",
            "set_blocked_applications",
            # Schedule: replaced by the schedule sub-resource family.
            "get_profile_schedule",
            "set_profile_schedule",
            # Devices: the three-argument block_device(id, blocked, net) form
            # was replaced by separate block_device()/unblock_device().
        ],
    )
    def test_wrapper_is_absent(self, name):
        """Test the removed wrapper name is not an attribute of EeroClient."""
        client = EeroClient()
        assert not hasattr(client, name)

    def test_block_device_no_longer_accepts_a_blocked_flag(self):
        """Test block_device is the two-argument (device_id, network_id) form."""
        client = EeroClient()
        sig = inspect.signature(client.block_device)
        with pytest.raises(TypeError):
            sig.bind("device_id", True, network_id="network_123")
        # The current two-argument form binds cleanly.
        sig.bind("device_id", network_id="network_123")

    def test_unblock_device_exists_as_its_own_wrapper(self):
        """Test unblock_device is a distinct wrapper, not a block_device(False) call."""
        client = EeroClient()
        assert hasattr(client, "unblock_device")


# ========================== Link-aware parent resolution ==========================


class TestClientParentResolutionHelpers:
    """Tests for the private cache-lookup helpers that build `parent=` kwargs."""

    def test_network_parent_kwargs_empty_when_nothing_cached(self):
        """Test the helper omits `parent` entirely when nothing is cached."""
        client = EeroClient()

        assert client._network_parent_kwargs("network_123") == {}

    def test_network_parent_kwargs_returns_cached_envelope(self):
        """Test the helper surfaces the fresh cached network envelope."""
        client = EeroClient()
        envelope = {"meta": {"code": 200}, "data": {"id": "network_123"}}
        client._update_cache("network", "network_123", envelope)

        assert client._network_parent_kwargs("network_123") == {"parent": envelope}

    def test_network_parent_kwargs_ignores_expired_cache(self):
        """Test a stale cached envelope is not surfaced as parent."""
        client = EeroClient(cache_timeout=1)
        envelope = {"meta": {"code": 200}, "data": {"id": "network_123"}}
        client._cache["network"]["network_123"] = {
            "data": envelope,
            "timestamp": time.monotonic() - 120,
        }

        assert client._network_parent_kwargs("network_123") == {}

    def test_network_parent_kwargs_scoped_to_the_right_network(self):
        """Test caching one network's envelope does not leak into another's lookup."""
        client = EeroClient()
        client._update_cache("network", "network_123", {"data": {"id": "network_123"}})

        assert client._network_parent_kwargs("network_456") == {}

    def test_eero_parent_kwargs_empty_when_nothing_cached(self):
        """Test the eero helper omits `parent` when the eeros list is not cached."""
        client = EeroClient()

        assert client._eero_parent_kwargs("network_123", "eero_1") == {}

    def test_eero_parent_kwargs_matches_by_id(self):
        """Test the eero helper finds an entry by its `id` field."""
        client = EeroClient()
        eero_entry = {"id": "eero_1", "url": "/2.2/networks/network_123/eeros/eero_1"}
        response = {"meta": {"code": 200}, "data": [eero_entry]}
        client._update_cache("eeros", "network_123_eeros", response)

        assert client._eero_parent_kwargs("network_123", "eero_1") == {"parent": eero_entry}

    def test_eero_parent_kwargs_matches_by_trailing_url_segment(self):
        """Test the eero helper falls back to matching the trailing URL segment."""
        client = EeroClient()
        eero_entry = {"url": "/2.2/networks/network_123/eeros/eero_1"}
        response = {"meta": {"code": 200}, "data": [eero_entry]}
        client._update_cache("eeros", "network_123_eeros", response)

        assert client._eero_parent_kwargs("network_123", "eero_1") == {"parent": eero_entry}

    def test_eero_parent_kwargs_no_match_returns_empty(self):
        """Test an eero ID absent from the cached list yields no parent."""
        client = EeroClient()
        response = {"meta": {"code": 200}, "data": [{"id": "eero_other"}]}
        client._update_cache("eeros", "network_123_eeros", response)

        assert client._eero_parent_kwargs("network_123", "eero_1") == {}

    def test_device_parent_kwargs_returns_cached_device_envelope(self):
        """Test the device helper surfaces a fresh single-device cache entry."""
        client = EeroClient()
        envelope = {"meta": {"code": 200}, "data": {"mac": "dev_1"}}
        client._update_cache("devices", "network_123_dev_1", envelope)

        assert client._device_parent_kwargs("network_123", "dev_1") == {"parent": envelope}

    def test_device_parent_kwargs_empty_when_nothing_cached(self):
        """Test the device helper omits `parent` when nothing is cached."""
        client = EeroClient()

        assert client._device_parent_kwargs("network_123", "dev_1") == {}

    @pytest.mark.asyncio
    async def test_get_eeros_forwards_parent_when_network_cached(self, mock_session):
        """Test get_eeros passes the cached network envelope as parent."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        network_envelope = {"meta": {"code": 200}, "data": {"id": "network_123"}}
        client._update_cache("network", "network_123", network_envelope)
        client._api.eeros.get_eeros = AsyncMock(return_value={"meta": {"code": 200}, "data": []})

        await client.get_eeros()

        client._api.eeros.get_eeros.assert_awaited_once_with("network_123", parent=network_envelope)

    @pytest.mark.asyncio
    async def test_get_eeros_omits_parent_when_network_not_cached(self, mock_session):
        """Test get_eeros omits `parent` entirely with a cold network cache."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        client._api.eeros.get_eeros = AsyncMock(return_value={"meta": {"code": 200}, "data": []})

        await client.get_eeros()

        client._api.eeros.get_eeros.assert_awaited_once_with("network_123")

    @pytest.mark.asyncio
    async def test_reboot_eero_forwards_matching_cached_eero_as_parent(self, mock_session):
        """Test reboot_eero resolves parent from the cached eeros list."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        eero_entry = {"id": "eero_1", "url": "/2.2/networks/network_123/eeros/eero_1"}
        client._update_cache(
            "eeros", "network_123_eeros", {"meta": {"code": 200}, "data": [eero_entry]}
        )
        client._api.eeros.reboot_eero = AsyncMock(return_value={"meta": {"code": 200}, "data": {}})

        await client.reboot_eero("eero_1")

        client._api.eeros.reboot_eero.assert_awaited_once_with(
            "network_123", "eero_1", parent=eero_entry
        )


# ========================== Cache isolation (item 4) ==========================


class TestCacheIsolation:
    """The cache and the object returned to a caller are independent copies.

    See the ``EeroClient`` class docstring for the full contract: every
    cache write stores a deep copy, and every cache read (including the
    internal ``parent=`` lookups) returns a deep copy.
    """

    def test_update_cache_stores_independent_copy(self):
        """Mutating the source object after `_update_cache` must not affect the cache."""
        client = EeroClient()
        source = {"meta": {"code": 200}, "data": {"id": "network_123", "name": "original"}}

        client._update_cache("network", "network_123", source)
        source["data"]["name"] = "mutated-after-cache-write"
        source["data"]["new_key"] = "leaked"

        cached = client._cache["network"]["network_123"]["data"]
        assert cached["data"]["name"] == "original"
        assert "new_key" not in cached["data"]

    def test_get_from_cache_returns_independent_copy(self):
        """Mutating a value returned by `_get_from_cache` must not affect the cache."""
        client = EeroClient()
        envelope = {"meta": {"code": 200}, "data": {"id": "network_123", "name": "original"}}
        client._update_cache("network", "network_123", envelope)

        first_read = client._get_from_cache("network", "network_123")
        first_read["data"]["name"] = "mutated-by-caller"
        first_read["data"]["new_key"] = "leaked"

        second_read = client._get_from_cache("network", "network_123")
        assert second_read["data"]["name"] == "original"
        assert "new_key" not in second_read["data"]

    @pytest.mark.asyncio
    async def test_mutating_returned_envelope_does_not_poison_next_cached_read(self, mock_session):
        """Mutating a response returned from a public method leaves the cache untouched."""
        client = EeroClient(session=mock_session)
        network_id = "network_123"
        client._api.networks.get_network = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"id": network_id, "name": "original"}}
        )

        response = await client.get_network(network_id)
        response["data"]["name"] = "mutated-by-caller"
        response["data"]["new_key"] = "leaked"

        cached_again = await client.get_network(network_id)
        assert cached_again["data"]["name"] == "original"
        assert "new_key" not in cached_again["data"]
        # The mutation on the first call's own return value is real and
        # independent -- it simply never reached the cache.
        assert response["data"]["name"] == "mutated-by-caller"

    @pytest.mark.asyncio
    async def test_mutating_returned_envelope_does_not_poison_parent_kwargs(self, mock_session):
        """Mutating a returned network envelope leaves later `parent=` kwargs unaffected."""
        client = EeroClient(session=mock_session)
        network_id = "network_123"
        client._api.networks.get_network = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"id": network_id, "name": "original"}}
        )
        client._api.eeros.get_eeros = AsyncMock(return_value={"meta": {"code": 200}, "data": []})

        response = await client.get_network(network_id)
        response["data"]["name"] = "mutated-by-caller"
        response["data"]["new_key"] = "leaked"

        await client.get_eeros(network_id)

        _, kwargs = client._api.eeros.get_eeros.call_args
        parent = kwargs["parent"]
        assert parent["data"]["name"] == "original"
        assert "new_key" not in parent["data"]

    def test_eero_parent_kwargs_match_is_independent_of_cache(self):
        """The eero entry returned via `_eero_parent_kwargs` is a copy, not a cache alias."""
        client = EeroClient()
        eero_entry = {"id": "eero_1", "url": "/2.2/networks/network_123/eeros/eero_1"}
        client._update_cache(
            "eeros", "network_123_eeros", {"meta": {"code": 200}, "data": [eero_entry]}
        )

        result = client._eero_parent_kwargs("network_123", "eero_1")
        result["parent"]["id"] = "mutated"

        second_result = client._eero_parent_kwargs("network_123", "eero_1")
        assert second_result["parent"]["id"] == "eero_1"


# ========================== In-flight reads versus invalidation ==========================

# A hang guard only: the events below decide the ordering, never this bound.
INFLIGHT_WAIT_SECONDS = 30

# (reader, reader args, domain, domain method, cache key, subkey, invalidator, invalidator args)
INFLIGHT_INVALIDATION_CASES = [
    (
        "get_network",
        (),
        "networks",
        "get_network",
        "network",
        "n1",
        "_invalidate_network_cache",
        ("n1",),
    ),
    (
        "get_eeros",
        (),
        "eeros",
        "get_eeros",
        "eeros",
        "n1_eeros",
        "_invalidate_eeros_cache",
        ("n1",),
    ),
    (
        "get_devices",
        (),
        "devices",
        "get_devices",
        "devices",
        "n1_devices",
        "_invalidate_device_cache",
        ("n1", "d1"),
    ),
    (
        "get_device",
        ("d1",),
        "devices",
        "get_device",
        "devices",
        "n1_d1",
        "_invalidate_device_cache",
        ("n1", "d1"),
    ),
    (
        "get_profiles",
        (),
        "profiles",
        "get_profiles",
        "profiles",
        "n1_profiles",
        "_invalidate_profiles_list_cache",
        ("n1",),
    ),
    (
        "get_profile",
        ("p1",),
        "profiles",
        "get_profile",
        "profiles",
        "n1_p1",
        "_invalidate_profile_cache",
        ("n1", "p1"),
    ),
    (
        "get_profile",
        ("p1",),
        "profiles",
        "get_profile",
        "profiles",
        "n1_p1",
        "_invalidate_all_profile_caches",
        ("n1",),
    ),
    ("get_account", (), "account", "get_account", "account", None, "clear_cache", ()),
    ("get_networks", (), "networks", "get_networks", "networks", None, "clear_cache", ()),
]

# (public write, args, kwargs, account API method it calls)
INFLIGHT_ACCOUNT_WRITES = [
    ("set_account_name", ("name",), {}, "set_name"),
    ("verify_account_email", ("code",), {}, "verify_email"),
    ("verify_account_phone", ("code",), {}, "verify_phone"),
    ("set_account_consents", (), {"marketing_emails": True}, "set_consents"),
]


class TestInflightReadInvalidation:
    """A read overtaken by an invalidation must not populate the cache.

    Each test holds a read open on an event, runs the invalidation while it
    is in flight, then releases it. The caller still receives its response,
    but the entry stays empty and the next read fetches again.
    """

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and an account read that finds no networks.

        The empty account result keeps the ``get_networks`` fallback from
        reaching the transport when the held ``/networks`` read has no networks.
        """
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "n1"
        client._api.account.get_account = AsyncMock(return_value={"meta": {"code": 200}})
        return client

    @staticmethod
    async def _assert_fill_rejected(
        client, domain, method, key, subkey, read, invalidate, *, cached_before=False
    ):
        """Hold ``read`` in flight across ``invalidate`` and check the cache stays empty.

        Args:
            client: The client under test.
            domain: Name of the domain API whose ``method`` is held open.
            method: Name of the domain API call made by ``read``.
            key: Cache section ``read`` fills.
            subkey: Cache entry ``read`` fills, or None for a single-entry section.
            read: Zero-argument callable that performs the cached read.
            invalidate: Zero-argument callable that invalidates the cache; it may
                return an awaitable.
            cached_before: Whether the entry is populated before the read starts.
        """
        started, release = asyncio.Event(), asyncio.Event()
        stale = {"meta": {"code": 200}, "data": {"name": "old"}}
        fresh = {"meta": {"code": 200}, "data": {"name": "new"}}

        async def delayed(*args, **kwargs):
            started.set()
            await release.wait()
            return stale

        request = AsyncMock(side_effect=delayed)
        setattr(getattr(client._api, domain), method, request)
        if cached_before:
            client._update_cache(key, subkey, fresh)
        task = asyncio.create_task(read(refresh_cache=True))
        try:
            await asyncio.wait_for(started.wait(), INFLIGHT_WAIT_SECONDS)
            outcome = invalidate()
            if inspect.isawaitable(outcome):
                await outcome
        finally:
            release.set()

        assert await task == stale
        assert client._get_from_cache(key, subkey) is None
        request.side_effect = None
        request.return_value = fresh
        assert await read() == fresh
        assert await read() == fresh
        assert request.await_count == 2

    @pytest.mark.parametrize("cached_before", [False, True])
    @pytest.mark.parametrize(
        "case",
        INFLIGHT_INVALIDATION_CASES,
        ids=[f"{case[0]}-{case[6]}" for case in INFLIGHT_INVALIDATION_CASES],
    )
    async def test_invalidation_rejects_inflight_cache_fill(self, client, case, cached_before):
        """Every invalidator that bumps the epoch blocks the fill of an overtaken read."""
        reader, args, domain, method, key, subkey, invalidator, invalidator_args = case

        await self._assert_fill_rejected(
            client,
            domain,
            method,
            key,
            subkey,
            lambda **kwargs: getattr(client, reader)(*args, **kwargs),
            lambda: getattr(client, invalidator)(*invalidator_args),
            cached_before=cached_before,
        )

    async def test_public_write_cannot_be_undone_by_an_inflight_read(self, client):
        """A public write that invalidates the cache wins over a read already in flight."""
        client._api.devices.set_device_nickname = AsyncMock(return_value={"data": {}})

        await self._assert_fill_rejected(
            client,
            "devices",
            "get_device",
            "devices",
            "n1_d1",
            lambda **kwargs: client.get_device("d1", **kwargs),
            lambda: client.set_device_nickname("d1", "new"),
        )

    @pytest.mark.parametrize("cached_before", [False, True])
    @pytest.mark.parametrize(
        ("writer", "args", "kwargs", "method"),
        INFLIGHT_ACCOUNT_WRITES,
        ids=[write[0] for write in INFLIGHT_ACCOUNT_WRITES],
    )
    async def test_account_write_rejects_inflight_account_fill(
        self, client, writer, args, kwargs, method, cached_before
    ):
        """The account writes block the fill of an account read already in flight."""
        setattr(client._api.account, method, AsyncMock(return_value={"meta": {"code": 200}}))

        await self._assert_fill_rejected(
            client,
            "account",
            "get_account",
            "account",
            None,
            client.get_account,
            lambda: getattr(client, writer)(*args, **kwargs),
            cached_before=cached_before,
        )


MAC_SPELLINGS = [
    "aabbccddeeff",
    "AA:BB:CC:DD:EE:FF",
    "aa-bb-cc-dd-ee-ff",
    "aabb.ccdd.eeff",
    "/2.2/networks/n1/devices/aabbccddeeff",
    "/2.2/networks/n1/devices/AA:BB:CC:DD:EE:FF/",
    "https://api.example.test/2.2/networks/n1/devices/aabbccddeeff",
]

# (client method, arguments after the device id, domain API, domain method)
DEVICE_WRITES = [
    ("set_device_nickname", ("new",), "devices", "set_device_nickname"),
    ("block_device", (), "devices", "block_device"),
    ("unblock_device", (), "devices", "unblock_device"),
    ("pause_device", (True,), "devices", "pause_device"),
    ("set_device_type", ("phone",), "devices", "set_device_type"),
    ("set_device_labels", (), "devices", "set_device_labels"),
]


class TestDeviceCacheKeys:
    """Every spelling of a device identifier shares one cache entry."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and stubbed device calls."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "n1"
        ok = {"meta": {"code": 200}, "data": {"id": "d1"}}
        for name in (
            "get_device",
            "update_device_via_link",
            *(write[3] for write in DEVICE_WRITES),
        ):
            setattr(client._api.devices, name, AsyncMock(return_value=ok))
        client._api.wan.set_device_secondary_wan_access = AsyncMock(return_value=ok)
        return client

    @pytest.mark.parametrize("spelling", MAC_SPELLINGS)
    def test_mac_spellings_share_one_key(self, spelling):
        """Separators, case, path and URL forms of a MAC all map to the same key."""
        assert EeroClient._device_cache_key("n1", spelling) == "n1_aabbccddeeff"

    @pytest.mark.parametrize(
        ("device_id", "expected"),
        [
            ("d1", "n1_d1"),
            ("/2.2/networks/n1/devices/D1", "n1_D1"),
            ("ABC-123", "n1_ABC-123"),
            ("zz:bb:cc:dd:ee:ff", "n1_zz:bb:cc:dd:ee:ff"),
            ("aa:bb:cc:dd:ee:ff:00", "n1_aa:bb:cc:dd:ee:ff:00"),
        ],
    )
    def test_other_ids_are_kept_as_they_are(self, device_id, expected):
        """An id that is not a 12-hex MAC is only reduced to its last path segment."""
        assert EeroClient._device_cache_key("n1", device_id) == expected

    @pytest.mark.parametrize("device_id", ["", None])
    def test_invalid_id_is_rejected(self, device_id):
        """An empty or non-string id has no key."""
        with pytest.raises(EeroValidationException):
            EeroClient._device_cache_key("n1", device_id)

    async def test_equivalent_spellings_are_served_from_one_entry(self, client):
        """A read under one spelling is a cache hit for every other spelling."""
        first = await client.get_device("aabbccddeeff")
        for spelling in MAC_SPELLINGS:
            assert await client.get_device(spelling) == first

        assert client._api.devices.get_device.await_count == 1
        assert list(client._cache["devices"]) == ["n1_aabbccddeeff"]

    async def test_requests_carry_the_callers_spelling(self, client):
        """Only the cache key is canonicalised; the API receives the caller's value."""
        await client.get_device("AA:BB:CC:DD:EE:FF")
        await client.pause_device("AA:BB:CC:DD:EE:FF", True)

        client._api.devices.get_device.assert_awaited_once_with("n1", "AA:BB:CC:DD:EE:FF")
        client._api.devices.pause_device.assert_awaited_once_with("n1", "AA:BB:CC:DD:EE:FF", True)

    async def test_pause_by_colon_form_invalidates_entry_read_by_bare_form(self, client):
        """The scenario from the issue: the write must not leave the old entry behind."""
        await client.get_device("aabbccddeeff")
        assert client._api.devices.get_device.await_count == 1

        await client.pause_device("AA:BB:CC:DD:EE:FF", True)
        assert "n1_aabbccddeeff" not in client._cache["devices"]

        await client.get_device("aabbccddeeff")
        assert client._api.devices.get_device.await_count == 2

    @pytest.mark.parametrize(
        ("method", "args", "domain", "domain_method"),
        DEVICE_WRITES,
        ids=[write[0] for write in DEVICE_WRITES],
    )
    async def test_every_device_write_invalidates_across_spellings(
        self, client, method, args, domain, domain_method
    ):
        """Each wrapper drops the entry and the device list however the id is spelled."""
        for spelling in MAC_SPELLINGS:
            client._update_cache("devices", "n1_aabbccddeeff", {"data": {}})
            client._update_cache("devices", "n1_devices", {"data": []})

            await getattr(client, method)(spelling, *args)

            assert client._cache["devices"] == {}, spelling

    async def test_update_device_via_link_invalidates_across_spellings(self, client):
        """The link-based update drops the entry read under another spelling."""
        client._update_cache("devices", "n1_aabbccddeeff", {"data": {}})

        await client.update_device_via_link("AA:BB:CC:DD:EE:FF", nickname="x")

        assert client._cache["devices"] == {}

    async def test_secondary_wan_write_invalidates_across_spellings(self, client):
        """The secondary-WAN access write drops the device entry too."""
        client._update_cache("devices", "n1_aabbccddeeff", {"data": {}})

        await client.set_device_secondary_wan_access("AA:BB:CC:DD:EE:FF", deny=True)

        assert client._cache["devices"] == {}

    async def test_cached_envelope_is_reused_as_parent_across_spellings(self, client):
        """A cached device envelope is found as ``parent`` whichever way it was read."""
        await client.get_device("aabbccddeeff")

        assert client._device_parent_kwargs("n1", "AA:BB:CC:DD:EE:FF") == {
            "parent": {"meta": {"code": 200}, "data": {"id": "d1"}}
        }


class TestSetProfileDevicesInvalidation:
    """Assigning devices to a profile drops what reports the old assignment."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and a stubbed profile write."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "n1"
        client._api.profiles.set_profile_devices = AsyncMock(return_value={"meta": {"code": 200}})
        return client

    @staticmethod
    def _seed(client, *keys):
        for key in keys:
            client._update_cache("devices", key, {"data": {}})

    async def test_named_devices_and_device_list_are_invalidated(self, client):
        """Each named device, in any spelling, and the network's device list go."""
        self._seed(client, "n1_aabbccddeeff", "n1_d1", "n1_devices", "n1_other")
        client._update_cache("profiles", "n1_p1", {"data": {}})
        client._update_cache("profiles", "n1_profiles", {"data": []})
        epoch = client._cache_epoch

        await client.set_profile_devices(
            "p1",
            ["/2.2/networks/n1/devices/AA:BB:CC:DD:EE:FF", "/2.2/networks/n1/devices/d1"],
        )

        assert list(client._cache["devices"]) == ["n1_other"]
        assert client._cache["profiles"] == {}
        assert client._cache_epoch > epoch

    async def test_request_carries_the_urls_as_given(self, client):
        """The URLs sent to the API are not rewritten."""
        urls = ["/2.2/networks/n1/devices/AA:BB:CC:DD:EE:FF"]

        await client.set_profile_devices("p1", urls)

        client._api.profiles.set_profile_devices.assert_awaited_once_with("n1", "p1", urls)

    async def test_empty_assignment_still_drops_the_device_list(self, client):
        """Clearing a profile cannot name devices but the list still changes."""
        self._seed(client, "n1_devices", "n1_d1")

        await client.set_profile_devices("p1", [])

        assert list(client._cache["devices"]) == ["n1_d1"]

    async def test_unusable_entries_do_not_fail_a_completed_write(self, client):
        """The write has been applied by then, so odd entries are skipped, not raised."""
        self._seed(client, "n1_devices", "n1_d1")

        await client.set_profile_devices("p1", ["", "/2.2/networks/n1/devices/d1"])

        assert client._cache["devices"] == {}

    async def test_failed_write_leaves_the_cache_alone(self, client):
        """Nothing is invalidated when the write raises."""
        client._api.profiles.set_profile_devices.side_effect = EeroException("boom")
        self._seed(client, "n1_d1", "n1_devices")

        with pytest.raises(EeroException):
            await client.set_profile_devices("p1", ["/2.2/networks/n1/devices/d1"])

        assert set(client._cache["devices"]) == {"n1_d1", "n1_devices"}


def _session_transitions(client):
    """Return (name, coroutine factory) pairs, one per session transition.

    Args:
        client: The client whose lower layers are stubbed in place.

    Returns:
        A list of ``(name, call)`` pairs where ``call()`` runs that transition.
    """
    client._api.login = AsyncMock(return_value=True)
    client._api.verify = AsyncMock(return_value=True)
    client._api.logout = AsyncMock(return_value=True)
    client._api.auth.set_session_token = AsyncMock()
    client._api.auth.clear_session_token = AsyncMock()
    return [
        ("login", lambda: client.login("user")),
        ("verify", lambda: client.verify("123456")),
        ("logout", client.logout),
        ("set_session_token", lambda: client.set_session_token("token")),
        ("clear_session_token", client.clear_session_token),
    ]


SESSION_TRANSITIONS = ["login", "verify", "logout", "set_session_token", "clear_session_token"]


class TestPreferredNetworkAcrossSessionChanges:
    """An auto-discovered network is dropped on a session change; an explicit one is kept."""

    @pytest.fixture
    def client(self, mock_session):
        """A client whose auth layer is stubbed."""
        return EeroClient(session=mock_session)

    @staticmethod
    def _transition(client, name):
        return dict(_session_transitions(client))[name]()

    @staticmethod
    async def _discover(client, network_id):
        """Let the client discover ``network_id`` the way a first call would."""
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"networks": [{"id": network_id}]}}
        )
        await client.get_networks(refresh_cache=True)

    @pytest.mark.parametrize("name", SESSION_TRANSITIONS)
    async def test_discovered_network_is_reset(self, client, name):
        """The next call without ``network_id`` rediscovers instead of reusing the old one."""
        await self._discover(client, "n1")
        assert client.preferred_network_id == "n1"

        await self._transition(client, name)

        assert client.preferred_network_id is None
        await self._discover(client, "n2")
        assert await client._ensure_network_id(None) == "n2"

    @pytest.mark.parametrize("name", SESSION_TRANSITIONS)
    async def test_explicit_network_survives(self, client, name):
        """A network chosen with ``set_preferred_network`` is kept."""
        client.set_preferred_network("n1")

        await self._transition(client, name)

        assert client.preferred_network_id == "n1"

    async def test_explicit_choice_wins_over_a_later_discovery(self, client):
        """Choosing explicitly after discovery makes the value survive."""
        await self._discover(client, "n1")
        client.set_preferred_network(7)

        await self._transition(client, "set_session_token")

        assert client.preferred_network_id == "7"

    @pytest.mark.parametrize("name", ["login", "verify", "logout"])
    async def test_failed_transition_keeps_the_discovered_network(self, client, name):
        """A login, verify or logout that reports failure changes nothing."""
        await self._discover(client, "n1")
        transitions = dict(_session_transitions(client))
        getattr(client._api, name).return_value = False

        await transitions[name]()

        assert client.preferred_network_id == "n1"


class TestExpiredEntryPruning:
    """Reading an expired entry removes it."""

    @pytest.fixture
    def client(self):
        """A client whose cache entries are all older than the timeout."""
        return EeroClient(cache_timeout=60)

    @staticmethod
    def _expired():
        return {"data": {"stale": True}, "timestamp": time.monotonic() - 120}

    def test_expired_keyed_entry_is_deleted(self, client):
        """The entry is gone after the check, not just reported invalid."""
        client._cache["devices"]["n1_d1"] = self._expired()
        client._cache["devices"]["n1_d2"] = {"data": {}, "timestamp": time.monotonic()}

        assert client._is_cache_valid("devices", "n1_d1") is False

        assert list(client._cache["devices"]) == ["n1_d2"]
        assert client._get_from_cache("devices", "n1_d1") is None

    def test_expired_single_entry_is_reset(self, client):
        """A single-entry section is removed, leaving no placeholder."""
        client._cache["networks"] = self._expired()

        assert client._is_cache_valid("networks") is False

        assert "networks" not in client._cache
        assert client._get_from_cache("networks") is None

    def test_fresh_entries_are_left_alone(self, client):
        """Pruning never touches a valid entry."""
        client._update_cache("devices", "n1_d1", {"x": 1})
        client._update_cache("account", None, {"y": 2})

        assert client._is_cache_valid("devices", "n1_d1") is True
        assert client._is_cache_valid("account") is True

        assert client._get_from_cache("devices", "n1_d1") == {"x": 1}
        assert client._get_from_cache("account") == {"y": 2}

    def test_repeated_checks_of_a_pruned_entry_are_safe(self, client):
        """Once removed, further checks just report a miss."""
        client._cache["profiles"]["n1_p1"] = self._expired()

        assert client._is_cache_valid("profiles", "n1_p1") is False
        assert client._is_cache_valid("profiles", "n1_p1") is False
        assert client._cache["profiles"] == {}

    async def test_expired_entry_is_replaced_by_the_next_read(self, mock_session):
        """A read that finds a stale entry fetches and stores a fresh one."""
        client = EeroClient(session=mock_session, cache_timeout=60)
        client._preferred_network_id = "n1"
        fresh = {"meta": {"code": 200}, "data": {"id": "d1"}}
        client._api.devices.get_device = AsyncMock(return_value=fresh)
        client._cache["devices"]["n1_d1"] = self._expired()

        assert await client.get_device("d1") == fresh

        assert client._get_from_cache("devices", "n1_d1") == fresh
        assert client._is_cache_valid("devices", "n1_d1") is True


# ========================== Placeholder-free cache (#211) ==========================

SINGLE_SECTIONS = ["account", "networks"]
KEYED_SECTIONS = ["network", "eeros", "devices", "profiles"]


@pytest.fixture
def clock(monkeypatch):
    """Control ``eero.client.time.monotonic``; starts at 1.0 (a just-booted host)."""
    state = SimpleNamespace(now=1.0)
    monkeypatch.setattr(eero_client_module, "time", SimpleNamespace(monotonic=lambda: state.now))
    return state


class TestCacheHasNoPlaceholders:
    """Expired, cleared and invalidated entries are removed, whatever the host uptime (#211)."""

    NET = {"url": "/2.2/networks/111", "name": "lakehouse"}
    NETWORKS = {"meta": {"code": 200}, "data": {"networks": [NET]}}
    ACCOUNT = {"meta": {"code": 200}, "data": {"networks": {"data": [NET]}}}
    NETWORK = {"meta": {"code": 200}, "data": {"url": "/2.2/networks/111"}}

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and mocked /networks, /account, /networks/{id}."""
        client = EeroClient(session=mock_session, cache_timeout=60)
        client.set_preferred_network("111")
        client._api.networks.get_networks = AsyncMock(return_value=self.NETWORKS)
        client._api.networks.get_network = AsyncMock(return_value=self.NETWORK)
        client._api.account.get_account = AsyncMock(return_value=self.ACCOUNT)
        return client

    @staticmethod
    def _store_everything(client):
        client._update_cache("account", None, {"a": 1})
        client._update_cache("networks", None, {"n": 1})
        for section in KEYED_SECTIONS:
            client._update_cache(section, f"{section}_k", {"k": 1})

    # ---------- freshly constructed ----------

    @pytest.mark.parametrize("section", SINGLE_SECTIONS)
    def test_fresh_client_single_section_is_not_valid(self, clock, section):
        """Nothing is valid on a new client, even with a tiny monotonic clock."""
        client = EeroClient(cache_timeout=60)

        assert clock.now < client._cache_timeout
        assert client._is_cache_valid(section) is False
        assert client._get_from_cache(section) is None

    @pytest.mark.parametrize("section", KEYED_SECTIONS)
    def test_fresh_client_keyed_section_is_not_valid(self, clock, section):
        client = EeroClient(cache_timeout=60)

        assert clock.now < client._cache_timeout
        assert client._is_cache_valid(section, "anything") is False
        assert client._is_cache_valid(section) is False
        assert client._get_from_cache(section, "anything") is None

    # ---------- expiry ----------

    @pytest.mark.parametrize("section", SINGLE_SECTIONS)
    def test_expired_single_entry_is_removed_on_just_booted_host(self, clock, section):
        """No timestamp-0 placeholder is left to look fresh when the clock later reads small."""
        client = EeroClient(cache_timeout=60)
        clock.now = 10.0
        client._update_cache(section, None, {"x": 1})
        assert client._is_cache_valid(section) is True

        clock.now = 10.0 + client._cache_timeout + 1
        assert client._is_cache_valid(section) is False
        assert section not in client._cache

        clock.now = 5.0  # smaller than the old entry's timestamp, and than the timeout
        assert client._is_cache_valid(section) is False
        assert client._get_from_cache(section) is None
        clock.now = 1.0
        assert client._is_cache_valid(section) is False

    @pytest.mark.parametrize("section", KEYED_SECTIONS)
    def test_expired_keyed_entry_is_removed_on_just_booted_host(self, clock, section):
        client = EeroClient(cache_timeout=60)
        clock.now = 10.0
        client._update_cache(section, "k", {"x": 1})
        client._update_cache(section, "other", {"x": 2})

        clock.now = 10.0 + client._cache_timeout + 1
        assert client._is_cache_valid(section, "k") is False
        assert "k" not in client._cache[section]

        clock.now = 1.0
        assert client._is_cache_valid(section, "k") is False
        assert client._get_from_cache(section, "k") is None

    # ---------- clear_cache ----------

    def test_clear_cache_on_just_booted_host_leaves_nothing_valid(self, clock, client):
        """Cleared entries are invalid immediately, not after the cache timeout.

        In-flight reads across a clear are covered by TestInflightReadInvalidation.
        """
        clock.now = 10.0
        self._store_everything(client)
        epoch = client._cache_epoch
        clock.now = 12.0

        client.clear_cache()

        assert client._cache_epoch == epoch + 1
        for section in SINGLE_SECTIONS:
            assert section not in client._cache
            assert client._is_cache_valid(section) is False
            assert client._get_from_cache(section) is None
        for section in KEYED_SECTIONS:
            assert client._cache[section] == {}
            assert client._is_cache_valid(section, f"{section}_k") is False
            assert client._get_from_cache(section, f"{section}_k") is None

    def test_clear_cache_twice_is_safe(self, clock, client):
        self._store_everything(client)

        client.clear_cache()
        client.clear_cache()

        assert not any(client._is_cache_valid(s) for s in SINGLE_SECTIONS)
        assert all(client._cache[s] == {} for s in KEYED_SECTIONS)

    # ---------- _invalidate_account_cache ----------

    @pytest.mark.parametrize(
        "call",
        [
            lambda c: c.set_account_name("New Name"),
            lambda c: c.verify_account_email("123456"),
            lambda c: c.verify_account_phone("123456"),
            lambda c: c.set_account_consents(marketing_emails=True),
        ],
        ids=["set_name", "verify_email", "verify_phone", "set_consents"],
    )
    async def test_account_write_leaves_no_valid_account_entry(self, clock, client, call):
        """An account write removes the entry; it is not valid on a just-booted host."""
        for name in ("set_name", "verify_email", "verify_phone", "set_consents"):
            setattr(client._api.account, name, AsyncMock(return_value={"meta": {"code": 200}}))
        clock.now = 3.0
        client._update_cache("account", None, {"a": 1})
        client._update_cache("networks", None, {"n": 1})
        assert client._is_cache_valid("account") is True
        epoch = client._cache_epoch

        await call(client)

        assert "account" not in client._cache
        assert client._is_cache_valid("account") is False
        assert client._get_from_cache("account") is None
        assert client._cache_epoch == epoch + 1
        # Only the account entry is dropped.
        assert client._is_cache_valid("networks") is True

    # ---------- malformed entries ----------

    @pytest.mark.parametrize(
        "make_entry",
        [
            lambda t: "not-a-dict",
            lambda t: ["data", t],
            lambda t: None,
            lambda t: {"timestamp": t},
            lambda t: {"data": None, "timestamp": t},
            lambda t: {"data": {"x": 1}},
            lambda t: {"data": {"x": 1}, "timestamp": "1.0"},
            lambda t: {"data": {"x": 1}, "timestamp": None},
            lambda t: {"data": {"x": 1}, "timestamp": True},
        ],
        ids=[
            "str",
            "list",
            "none",
            "no-data",
            "data-none",
            "no-timestamp",
            "timestamp-str",
            "timestamp-none",
            "timestamp-bool",
        ],
    )
    @pytest.mark.parametrize("keyed", [False, True], ids=["single", "keyed"])
    def test_malformed_entry_is_never_valid(self, clock, make_entry, keyed):
        """Whatever the timestamp would imply, an entry that is not data + number is invalid."""
        clock.now = 1.5
        client = EeroClient(cache_timeout=60)
        entry = make_entry(1.0)
        if keyed:
            client._cache["devices"]["k"] = entry
            assert client._is_cache_valid("devices", "k") is False
        else:
            client._cache["networks"] = entry
            assert client._is_cache_valid("networks") is False

    @pytest.mark.parametrize("data", [{}, [], {"x": 1}, 0], ids=["dict", "list", "obj", "zero"])
    def test_well_formed_entry_with_non_none_data_is_valid(self, clock, data):
        """Positive control for the malformed-entry cases above."""
        clock.now = 1.5
        client = EeroClient(cache_timeout=60)
        client._cache["networks"] = {"data": data, "timestamp": 1.0}
        client._cache["devices"]["k"] = {"data": data, "timestamp": 1}

        assert client._is_cache_valid("networks") is True
        assert client._is_cache_valid("devices", "k") is True

    # ---------- end to end ----------

    async def test_get_account_refetches_after_clear_on_just_booted_host(self, clock, client):
        reader = client._api.account.get_account

        await client.get_account()
        await client.get_account()
        assert reader.await_count == 1  # second call was a cache hit

        client.clear_cache()
        await client.get_account()
        assert reader.await_count == 2
        await client.get_account()
        assert reader.await_count == 2

    async def test_get_networks_refetches_after_clear_on_just_booted_host(self, clock, client):
        reader = client._api.networks.get_networks

        await client.get_networks()
        await client.get_networks()
        assert reader.await_count == 1

        client.clear_cache()
        await client.get_networks()
        assert reader.await_count == 2
        await client.get_networks()
        assert reader.await_count == 2

    async def test_clear_cache_clears_a_network_keyed_data(self, clock, client):
        """A network whose id is "data" must not make clear_cache misread its section."""
        reader = client._api.networks.get_network

        await client.get_network("data")
        await client.get_network("111")
        assert reader.await_count == 2

        client.clear_cache()
        assert client._cache["network"] == {}
        await client.get_network("data")
        await client.get_network("111")
        assert reader.await_count == 4

    async def test_get_network_keyed_cache_hits_and_refetches_after_clear(self, clock, client):
        reader = client._api.networks.get_network

        await client.get_network()
        await client.get_network()
        assert reader.await_count == 1

        client.clear_cache()
        await client.get_network()
        assert reader.await_count == 2
        await client.get_network()
        assert reader.await_count == 2

    async def test_entries_refetch_after_expiry_on_just_booted_host(self, clock, client):
        reader = client._api.networks.get_networks
        clock.now = 10.0
        await client.get_networks()
        clock.now = 10.0 + client._cache_timeout + 1

        await client.get_networks()

        assert reader.await_count == 2

    # ---------- #208: superseded-entry logic with removal-based expiry ----------

    async def test_account_failure_after_networks_entry_expired_caches_nothing(self, clock, client):
        """The networks entry is already removed when the refresh's /account read fails."""
        clock.now = 10.0
        await client.get_networks()
        clock.now = 10.0 + client._cache_timeout + 1
        assert client._is_cache_valid("networks") is False
        assert "networks" not in client._cache
        client._api.account.get_account = AsyncMock(side_effect=EeroTimeoutException("Timed out"))

        result = await client.get_networks(refresh_cache=True)

        assert result == self.NETWORKS
        assert "networks" not in client._cache
        assert client._is_cache_valid("networks") is False
        clock.now = 1.0
        assert client._is_cache_valid("networks") is False
        assert client._get_from_cache("networks") is None

    async def test_failed_account_read_keeps_newer_entry_replacing_an_expired_one(
        self, clock, client
    ):
        """An older entry exists (expired) and another call stores a newer one mid-read."""
        clock.now = 10.0
        await client.get_networks()
        clock.now = 10.0 + client._cache_timeout + 1  # both entries stale, not yet evicted
        newer = {
            "meta": {"code": 200},
            "data": {"networks": [self.NET, {"url": "/2.2/networks/2"}]},
        }

        async def store_newer_then_fail():
            client._update_cache("networks", None, newer)
            raise EeroTimeoutException("Timed out")

        client._api.account.get_account = AsyncMock(side_effect=store_newer_then_fail)

        await client.get_networks(refresh_cache=True)

        assert client._is_cache_valid("networks") is True
        assert client._get_from_cache("networks") == newer


class TestEeroClientPasswordValidation:
    """Tests that the facade rejects unintended passwords before resolving or sending."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and a stubbed auth token."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        client._api.auth.get_auth_token = AsyncMock(return_value="auth_token")
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize("method", [method for method, _ in PASSWORD_WRITES])
    @pytest.mark.parametrize("password", INVALID_PASSWORDS)
    async def test_invalid_password_sends_no_request(self, client, mock_session, method, password):
        """Test a non-string or empty password is rejected before auth and transport."""
        with pytest.raises(EeroValidationException, match="password.*non-empty string"):
            await getattr(client, method)(password)

        client._api.auth.get_auth_token.assert_not_awaited()
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("method,suffix", PASSWORD_WRITES)
    @pytest.mark.parametrize("password", VALID_PASSWORDS)
    async def test_valid_password_is_forwarded_unchanged(
        self, client, mock_session, method, suffix, password
    ):
        """Test a string password, even "None" or space-padded, is sent verbatim as form data."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await getattr(client, method)(password)

        client._api.auth.get_auth_token.assert_awaited_once()
        call_args = mock_session.request.call_args
        assert call_args.args == (
            "PUT",
            f"https://api-user.e2ro.com/2.2/networks/network_123/{suffix}",
        )
        assert call_args.kwargs["data"] == {"password": password}
        assert "json" not in call_args.kwargs


class TestEeroClientNameValidation:
    """Tests that the facade rejects unintended names and flags before resolving or sending."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and a stubbed auth token."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        client._api.auth.get_auth_token = AsyncMock(return_value="auth_token")
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize("name", INVALID_NAMES)
    async def test_invalid_network_name_sends_no_request(self, client, mock_session, name):
        """Test a non-string or empty network name is rejected before auth and transport."""
        with pytest.raises(EeroValidationException, match="name.*non-empty string"):
            await client.set_network_name(name)

        client._api.auth.get_auth_token.assert_not_awaited()
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("name", VALID_NAMES)
    async def test_valid_network_name_is_forwarded_unchanged(self, client, mock_session, name):
        """Test a string name, even "None" or space-padded, is sent verbatim as form data."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await client.set_network_name(name)

        client._api.auth.get_auth_token.assert_awaited_once()
        call_args = mock_session.request.call_args
        assert call_args.args == (
            "PUT",
            "https://api-user.e2ro.com/2.2/networks/network_123/settings",
        )
        assert call_args.kwargs["data"] == {"name": name}
        assert "json" not in call_args.kwargs

    @pytest.mark.asyncio
    @pytest.mark.parametrize("name", INVALID_OPTIONAL_NAMES)
    async def test_invalid_guest_name_sends_no_request(self, client, mock_session, name):
        """Test a supplied guest name that is not a non-empty string is rejected."""
        with pytest.raises(EeroValidationException, match="name.*non-empty string"):
            await client.set_guest_network(True, name=name)

        client._api.auth.get_auth_token.assert_not_awaited()
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("enabled", INVALID_ENABLED)
    async def test_invalid_guest_enabled_sends_no_request(self, client, mock_session, enabled):
        """Test a non-bool enabled flag is rejected, not coerced to "true" or "false"."""
        with pytest.raises(EeroValidationException, match="enabled.*boolean"):
            await client.set_guest_network(enabled)

        client._api.auth.get_auth_token.assert_not_awaited()
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("name", VALID_NAMES)
    @pytest.mark.parametrize("enabled", [True, False])
    async def test_valid_guest_network_is_forwarded_unchanged(
        self, client, mock_session, enabled, name
    ):
        """Test a bool flag and a string name, even "None", are sent verbatim as form data."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await client.set_guest_network(enabled, name=name)

        client._api.auth.get_auth_token.assert_awaited_once()
        call_args = mock_session.request.call_args
        assert call_args.args == (
            "PUT",
            "https://api-user.e2ro.com/2.2/networks/network_123/guestnetwork",
        )
        assert call_args.kwargs["data"] == {
            "enabled": "true" if enabled else "false",
            "name": name,
        }
        assert "json" not in call_args.kwargs


class TestEeroClientValidatesBeforeResolvingNetwork:
    """Tests that setter inputs are validated before any network id resolution."""

    # (wrapper, resource method it forwards to, invalid args, valid args)
    _CASES = [
        ("set_network_name", "set_network_name", ("",), ("Home",)),
        ("set_network_password", "set_network_password", (None,), ("hunter2",)),
        ("set_guest_password", "set_guest_password", (0,), ("guestpw",)),
        ("set_guest_network", "set_guest_network", ("yes",), (True,)),
    ]

    @pytest.fixture
    def client(self, mock_session):
        """A client with no preferred network, discovery mocked, and writes stubbed."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"networks": [{"id": "network_123"}]}}
        )
        ok = {"meta": {"code": 200}, "data": {}}
        for _, method, _, _ in self._CASES:
            setattr(client._api.networks, method, AsyncMock(return_value=ok))
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "method", "invalid", "valid"), _CASES)
    async def test_invalid_input_never_triggers_discovery(
        self, client, wrapper, method, invalid, valid
    ):
        """Test an invalid input raises validation without discovery or a resource call."""
        with pytest.raises(EeroValidationException):
            await getattr(client, wrapper)(*invalid)

        client._api.networks.get_networks.assert_not_awaited()
        getattr(client._api.networks, method).assert_not_awaited()

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "method", "invalid", "valid"), _CASES)
    async def test_invalid_input_wins_over_discovery_failure(
        self, client, wrapper, method, invalid, valid
    ):
        """Test a failing discovery cannot mask the validation error."""
        client._api.networks.get_networks.side_effect = EeroException("discovery failed")

        with pytest.raises(EeroValidationException):
            await getattr(client, wrapper)(*invalid)

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "method", "invalid", "valid"), _CASES)
    async def test_valid_input_still_resolves_and_forwards(
        self, client, wrapper, method, invalid, valid
    ):
        """Test valid input with an explicit network id is forwarded to the resource method."""
        await getattr(client, wrapper)(*valid, network_id="network_123")

        client._api.networks.get_networks.assert_not_awaited()
        resource = getattr(client._api.networks, method)
        resource.assert_awaited_once()
        assert resource.await_args.args[0] == "network_123"

    @pytest.mark.asyncio
    async def test_valid_guest_network_still_discovers_network(self, client):
        """Test set_guest_network with valid input and no network id still auto-discovers."""
        await client.set_guest_network(True)

        client._api.networks.get_networks.assert_awaited_once()
        client._api.networks.set_guest_network.assert_awaited_once()
        assert client._api.networks.set_guest_network.await_args.args[0] == "network_123"


class TestEeroClientHide5gAndUpdateHour:
    """Tests for the set_hide_5g and set_preferred_update_hour facade wrappers."""

    # (wrapper, domain api, resource method, valid args, invalid args)
    _CASES = [
        ("set_hide_5g", "networks", "set_hide_5g", (True,), [None, 0, 1, "true"]),
        (
            "set_preferred_update_hour",
            "updates",
            "set_preferred_update_hour",
            (3,),
            [True, -1, 24, 1.5, "3", None],
        ),
    ]
    _ENVELOPE = {"meta": {"code": 200}, "data": {"sentinel": "n1"}}

    @pytest.fixture
    def client(self, mock_session):
        """A client with no preferred network, discovery mocked, and writes stubbed."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"networks": [{"id": "n1"}]}}
        )
        for _, api, method, _, _ in self._CASES:
            setattr(getattr(client._api, api), method, AsyncMock(return_value=self._ENVELOPE))
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "api", "method", "valid", "invalid"), _CASES)
    async def test_delegates_with_resolved_network_and_returns_envelope(
        self, client, wrapper, api, method, valid, invalid
    ):
        """Test the wrapper forwards the network id and value, returning the raw envelope."""
        result = await getattr(client, wrapper)(*valid, network_id="n1")

        getattr(getattr(client._api, api), method).assert_awaited_once_with("n1", *valid)
        assert result is self._ENVELOPE

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "api", "method", "valid", "invalid"), _CASES)
    async def test_uses_preferred_network(self, client, wrapper, api, method, valid, invalid):
        """Test the preferred network is used when no id is passed, without discovery."""
        client._preferred_network_id = "n2"

        await getattr(client, wrapper)(*valid)

        getattr(getattr(client._api, api), method).assert_awaited_once_with("n2", *valid)
        client._api.networks.get_networks.assert_not_awaited()

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "api", "method", "valid", "invalid"), _CASES)
    async def test_invalid_input_never_discovers_or_writes(
        self, client, wrapper, api, method, valid, invalid
    ):
        """Test invalid input raises before network resolution or any resource call."""
        for bad in invalid:
            with pytest.raises(EeroValidationException):
                await getattr(client, wrapper)(bad)

        client._api.networks.get_networks.assert_not_awaited()
        getattr(getattr(client._api, api), method).assert_not_awaited()

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "api", "method", "valid", "invalid"), _CASES)
    async def test_success_drops_network_cache_entry(
        self, client, wrapper, api, method, valid, invalid
    ):
        """Test a successful write evicts only that network's cached snapshot."""
        client._cache["network"]["n1"] = {"data": {"stale": True}}
        client._cache["network"]["n2"] = {"data": {"keep": True}}

        await getattr(client, wrapper)(*valid, network_id="n1")

        assert "n1" not in client._cache["network"]
        assert "n2" in client._cache["network"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(("wrapper", "api", "method", "valid", "invalid"), _CASES)
    async def test_failed_write_keeps_cache_entry(
        self, client, wrapper, api, method, valid, invalid
    ):
        """Test a failing write propagates and does not evict the cache."""
        getattr(getattr(client._api, api), method).side_effect = EeroException("boom")
        client._cache["network"]["n1"] = {"data": {"stale": True}}

        with pytest.raises(EeroException):
            await getattr(client, wrapper)(*valid, network_id="n1")

        assert "n1" in client._cache["network"]

    @pytest.mark.asyncio
    async def test_hide_5g_false_is_forwarded(self, client):
        """Test False (clear the flag) reaches the resource method as a real bool."""
        await client.set_hide_5g(False, network_id="n1")

        client._api.networks.set_hide_5g.assert_awaited_once_with("n1", False)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("hour", [0, 23])
    async def test_update_hour_boundaries_are_forwarded(self, client, hour):
        """Test the first and last valid hours are accepted."""
        await client.set_preferred_update_hour(hour, network_id="n1")

        client._api.updates.set_preferred_update_hour.assert_awaited_once_with("n1", hour)


# ========================== Cache invalidation for new write wrappers ==========================


class TestNewWriteWrapperCacheInvalidation:
    """Every new write wrapper evicts the cache bucket its resource lives in."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and every relevant domain call stubbed."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        ok = {"meta": {"code": 200}, "data": {}}
        for path in (
            "eeros.set_location",
            "eeros.get_connections",
            "networks.set_network_password",
            "networks.clear_network_password",
            "networks.set_guest_password",
            "networks.clear_guest_password",
            "sqm.set_sqm",
            "backup.set_backup_internet",
            "diagnostics.run_diagnostics",
            "updates.apply_update",
            "thread.set_thread_enabled",
            "thread.update_thread",
            "thread.regenerate_thread_credentials",
            "devices.update_device_via_link",
            "devices.set_device_type",
            "devices.set_device_labels",
            "profiles.create_profile",
        ):
            attr_path, method_name = path.rsplit(".", 1)
            setattr(getattr(client._api, attr_path), method_name, AsyncMock(return_value=ok))
        return client

    def _seed_network_cache(self, client):
        client._cache["network"]["network_123"] = {"data": {}, "timestamp": time.monotonic()}

    def _seed_eeros_cache(self, client):
        client._cache["eeros"]["network_123_eeros"] = {"data": [], "timestamp": time.monotonic()}

    def _seed_profiles_cache(self, client):
        client._cache["profiles"]["network_123_profiles"] = {
            "data": [],
            "timestamp": time.monotonic(),
        }

    def _seed_devices_cache(self, client, device_id="dev_1"):
        client._cache["devices"][f"network_123_{device_id}"] = {
            "data": {},
            "timestamp": time.monotonic(),
        }

    @pytest.mark.asyncio
    async def test_set_location_invalidates_eeros_cache(self, client):
        """Test set_location evicts the eeros bucket."""
        self._seed_eeros_cache(client)

        await client.set_location("eero_1", "Kitchen")

        assert "network_123_eeros" not in client._cache["eeros"]

    @pytest.mark.asyncio
    async def test_set_network_password_invalidates_network_cache(self, client):
        """Test set_network_password evicts the network bucket."""
        self._seed_network_cache(client)

        await client.set_network_password("hunter2")

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_clear_network_password_invalidates_network_cache(self, client):
        """Test clear_network_password evicts the network bucket."""
        self._seed_network_cache(client)

        await client.clear_network_password()

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_set_guest_password_invalidates_network_cache(self, client):
        """Test set_guest_password evicts the network bucket."""
        self._seed_network_cache(client)

        await client.set_guest_password("guestpw")

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_clear_guest_password_invalidates_network_cache(self, client):
        """Test clear_guest_password evicts the network bucket."""
        self._seed_network_cache(client)

        await client.clear_guest_password()

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_set_sqm_invalidates_network_cache(self, client):
        """Test set_sqm evicts the network bucket."""
        self._seed_network_cache(client)

        await client.set_sqm(True)

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize("enabled", [True, False])
    async def test_set_sqm_delegates_with_bool_and_network_id(self, client, enabled):
        """Test set_sqm forwards the bool and resolved network id to SqmAPI."""
        await client.set_sqm(enabled)

        client._api.sqm.set_sqm.assert_awaited_once()
        call = client._api.sqm.set_sqm.await_args
        assert call.args[:2] == ("network_123", enabled)

    @pytest.mark.asyncio
    async def test_set_backup_internet_invalidates_network_cache(self, client):
        """Test set_backup_internet evicts the network bucket."""
        self._seed_network_cache(client)

        await client.set_backup_internet(True)

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_apply_update_invalidates_network_cache(self, client):
        """Test apply_update evicts the network bucket."""
        self._seed_network_cache(client)

        await client.apply_update()

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_set_thread_enabled_invalidates_network_cache(self, client):
        """Test set_thread_enabled evicts the network bucket."""
        self._seed_network_cache(client)

        await client.set_thread_enabled(True)

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_update_thread_invalidates_network_cache(self, client):
        """Test update_thread evicts the network bucket."""
        self._seed_network_cache(client)

        await client.update_thread(thread_enable=True)

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_regenerate_thread_credentials_invalidates_network_cache(self, client):
        """Test regenerate_thread_credentials evicts the network bucket."""
        self._seed_network_cache(client)

        await client.regenerate_thread_credentials()

        assert "network_123" not in client._cache["network"]

    @pytest.mark.asyncio
    async def test_update_device_via_link_invalidates_device_cache(self, client):
        """Test update_device_via_link evicts both the single and list device cache."""
        self._seed_devices_cache(client)
        client._cache["devices"]["network_123_devices"] = {
            "data": [],
            "timestamp": time.monotonic(),
        }

        await client.update_device_via_link("dev_1", nickname="New Name")

        assert "network_123_dev_1" not in client._cache["devices"]
        assert "network_123_devices" not in client._cache["devices"]

    @pytest.mark.asyncio
    async def test_update_device_via_link_with_profile_invalidates_profile_cache(self, client):
        """A device's profile reassignment also evicts the profile cache.

        Mirrors set_profile_devices: reassigning a device to a different
        profile changes the membership both the single cached profile and
        the cached profiles list would otherwise still report.
        """
        self._seed_devices_cache(client)
        self._seed_profiles_cache(client)
        for key in ("network_123_profile_1", "network_123_profile_2", "other_net_profile_9"):
            client._cache["profiles"][key] = {"data": {}, "timestamp": time.monotonic()}

        await client.update_device_via_link(
            "dev_1",
            profile="/2.2/networks/network_123/profiles/profile_1",
        )

        # The destination profile, the (unknown) previous profile and the
        # list are all stale; another network's profiles are untouched.
        assert "network_123_profile_1" not in client._cache["profiles"]
        assert "network_123_profile_2" not in client._cache["profiles"]
        assert "network_123_profiles" not in client._cache["profiles"]
        assert "other_net_profile_9" in client._cache["profiles"]

    @pytest.mark.asyncio
    async def test_update_device_via_link_without_profile_leaves_profile_cache(self, client):
        """No profile kwarg means no profile-cache side effect."""
        self._seed_devices_cache(client)
        self._seed_profiles_cache(client)

        await client.update_device_via_link("dev_1", nickname="New Name")

        assert "network_123_profiles" in client._cache["profiles"]

    @pytest.mark.asyncio
    async def test_set_device_type_invalidates_device_cache(self, client):
        """Test set_device_type evicts the device cache."""
        self._seed_devices_cache(client)

        await client.set_device_type("dev_1", "computer")

        assert "network_123_dev_1" not in client._cache["devices"]

    @pytest.mark.asyncio
    async def test_set_device_labels_invalidates_device_cache(self, client):
        """Test set_device_labels evicts the device cache."""
        self._seed_devices_cache(client)

        await client.set_device_labels("dev_1", make_label="Acme")

        assert "network_123_dev_1" not in client._cache["devices"]

    @pytest.mark.asyncio
    async def test_create_profile_invalidates_profiles_list_cache(self, client):
        """Test create_profile evicts the profiles list cache."""
        self._seed_profiles_cache(client)

        await client.create_profile("New Profile")

        assert "network_123_profiles" not in client._cache["profiles"]


# ========================== Schedule write cache invalidation ==========================

_SCHEDULE_PATH = "/2.2/networks/network_123/profiles/prof_1/schedules/s1"


class TestScheduleWriteProfileCacheInvalidation:
    """Schedules are readable only through the profile, so every write evicts it."""

    @pytest.fixture
    def client(self, mock_session):
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        ok = {"meta": {"code": 200}, "data": {}}
        for name in (
            "create_schedule",
            "update_schedule",
            "delete_schedule",
            "clear_profile_schedule",
            "enable_bedtime",
        ):
            setattr(client._api.schedule, name, AsyncMock(return_value=ok))
        return client

    def _seed(self, client):
        entry = {"data": {}, "timestamp": time.monotonic()}
        client._cache["profiles"]["network_123_prof_1"] = dict(entry)
        client._cache["profiles"]["network_123_profiles"] = dict(entry)
        client._cache["profiles"]["network_123_prof_2"] = dict(entry)

    def _assert_evicted(self, client):
        assert "network_123_prof_1" not in client._cache["profiles"]
        assert "network_123_profiles" not in client._cache["profiles"]
        assert "network_123_prof_2" in client._cache["profiles"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "call",
        [
            lambda c: c.create_schedule(
                "prof_1", name="n", days=["Monday"], start="21:00", end="07:00"
            ),
            lambda c: c.update_schedule(_SCHEDULE_PATH, name="x"),
            lambda c: c.update_schedule({"url": _SCHEDULE_PATH}, name="x"),
            lambda c: c.delete_schedule(_SCHEDULE_PATH),
            lambda c: c.delete_schedule(f"https://api-user.e2ro.com{_SCHEDULE_PATH}"),
            lambda c: c.clear_profile_schedule("prof_1"),
            lambda c: c.enable_bedtime("prof_1", "21:00", "07:00"),
        ],
        ids=[
            "create",
            "update-path",
            "update-envelope",
            "delete-path",
            "delete-url",
            "clear",
            "enable_bedtime",
        ],
    )
    async def test_write_evicts_the_owning_profile_only(self, client, call):
        self._seed(client)

        await call(client)

        self._assert_evicted(client)

    @pytest.mark.asyncio
    async def test_failed_update_still_invalidates(self, client):
        """A timeout/5xx can follow a write the server applied."""
        self._seed(client)
        client._api.schedule.update_schedule.side_effect = RuntimeError("boom")

        with pytest.raises(RuntimeError):
            await client.update_schedule(_SCHEDULE_PATH, name="x")

        self._assert_evicted(client)

    @pytest.mark.asyncio
    async def test_failed_delete_still_invalidates(self, client):
        self._seed(client)
        client._api.schedule.delete_schedule.side_effect = RuntimeError("boom")

        with pytest.raises(RuntimeError):
            await client.delete_schedule(_SCHEDULE_PATH)

        self._assert_evicted(client)

    @pytest.mark.asyncio
    @pytest.mark.parametrize("method", ["update_schedule", "delete_schedule"])
    @pytest.mark.parametrize("bad", ["s1", {"url": "/2.2/networks/n/profiles/p"}, 5])
    async def test_bad_input_raises_before_any_request_and_invalidates_nothing(
        self, client, method, bad
    ):
        self._seed(client)
        kwargs = {"name": "x"} if method == "update_schedule" else {}
        epoch = client._cache_epoch

        with pytest.raises(EeroValidationException):
            await getattr(client, method)(bad, **kwargs)

        getattr(client._api.schedule, method).assert_not_called()
        assert client._cache_epoch == epoch
        assert set(client._cache["profiles"]) == {
            "network_123_prof_1",
            "network_123_profiles",
            "network_123_prof_2",
        }

    @pytest.mark.asyncio
    async def test_clear_invalidates_even_when_a_delete_fails_part_way(self, client):
        self._seed(client)
        client._api.schedule.clear_profile_schedule.side_effect = RuntimeError("boom")

        with pytest.raises(RuntimeError):
            await client.clear_profile_schedule("prof_1")

        self._assert_evicted(client)


class TestScheduleCreateWritesInvalidateOnFailure:
    """A timeout can follow a create the server applied, so a failure still evicts."""

    @pytest.fixture
    def client(self, mock_session):
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        for name in (
            "create_schedule",
            "enable_bedtime",
            "set_weekday_bedtime",
            "set_weekend_bedtime",
        ):
            setattr(client._api.schedule, name, AsyncMock(side_effect=RuntimeError("boom")))
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "name, call",
        [
            (
                "create_schedule",
                lambda c: c.create_schedule(
                    "prof_1", name="n", days=["Monday"], start="21:00", end="07:00"
                ),
            ),
            ("enable_bedtime", lambda c: c.enable_bedtime("prof_1", "21:00", "07:00")),
            ("set_weekday_bedtime", lambda c: c.set_weekday_bedtime("prof_1", "21:00", "07:00")),
            ("set_weekend_bedtime", lambda c: c.set_weekend_bedtime("prof_1", "21:00", "07:00")),
        ],
    )
    async def test_failure_still_invalidates_and_preserves_the_exception(self, client, name, call):
        entry = {"data": {}, "timestamp": time.monotonic()}
        client._cache["profiles"]["network_123_prof_1"] = dict(entry)
        client._cache["profiles"]["network_123_profiles"] = dict(entry)
        client._cache["profiles"]["network_123_prof_2"] = dict(entry)

        with pytest.raises(RuntimeError, match="boom"):
            await call(client)

        getattr(client._api.schedule, name).assert_awaited_once()
        assert set(client._cache["profiles"]) == {"network_123_prof_2"}

    @pytest.mark.asyncio
    async def test_unresolvable_network_raises_unmasked_before_any_request(self, mock_session):
        client = EeroClient(session=mock_session)
        client._api.schedule.create_schedule = AsyncMock()

        with pytest.raises(EeroException):
            await client.create_schedule(
                "prof_1", name="n", days=["Monday"], start="21:00", end="07:00"
            )

        client._api.schedule.create_schedule.assert_not_called()


class TestProfileCacheKeysAreNormalised:
    """A profile read by path or URL is evicted by writes that know only bare ids."""

    _PATH = "/2.2/networks/network_123/profiles/prof_1"
    _URL = "https://api-user.e2ro.com/2.2/networks/network_123/profiles/prof_1"

    @pytest.fixture
    def client(self, mock_session):
        client = EeroClient(session=mock_session)
        client._preferred_network_id = "network_123"
        ok = {"meta": {"code": 200}, "data": {}}
        client._api.profiles.get_profile = AsyncMock(return_value=ok)
        for name in ("create_schedule", "update_schedule", "delete_schedule"):
            setattr(client._api.schedule, name, AsyncMock(return_value=ok))
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize("form", ["bare", "path", "url"])
    async def test_every_form_shares_the_bare_id_entry(self, client, form):
        pid = {"bare": "prof_1", "path": self._PATH, "url": self._URL}[form]

        await client.get_profile(pid)
        await client.get_profile("prof_1")

        assert client._api.profiles.get_profile.await_count == 1
        assert "network_123_prof_1" in client._cache["profiles"]

    @pytest.mark.asyncio
    @pytest.mark.parametrize("form", ["path", "url"])
    @pytest.mark.parametrize(
        "write",
        [
            lambda c: c.create_schedule(
                "prof_1", name="n", days=["Monday"], start="21:00", end="07:00"
            ),
            lambda c: c.update_schedule(_SCHEDULE_PATH, name="x"),
            lambda c: c.delete_schedule(_SCHEDULE_PATH),
        ],
        ids=["create", "update", "delete"],
    )
    async def test_schedule_write_makes_the_next_read_refetch(self, client, form, write):
        pid = self._PATH if form == "path" else self._URL
        await client.get_profile(pid)
        assert client._api.profiles.get_profile.await_count == 1

        await write(client)
        await client.get_profile(pid)

        assert client._api.profiles.get_profile.await_count == 2

    @pytest.mark.asyncio
    async def test_network_path_shares_the_profiles_list_entry(self, client):
        client._api.profiles.get_profiles = AsyncMock(return_value={"data": []})
        net_path = "/2.2/networks/network_123"

        await client.get_profiles(network_id=net_path)
        await client.get_profiles(network_id="network_123")
        assert client._api.profiles.get_profiles.await_count == 1

        client._invalidate_all_profile_caches(net_path)
        assert "network_123_profiles" not in client._cache["profiles"]


# ========================== Phase 4 wrapper bindings ==========================

#: (dotted attribute path under EeroAPI, positional args, keyword args) for the
#: wrappers added with the new domain modules; the same binding check as above.
PHASE4_DOMAIN_CALL_SHAPES = [
    ("entitlements.get_features", ("net",), {}),
    ("entitlements.get_upsell_features", ("net",), {}),
    ("entitlements.get_model_capabilities", ("net",), {}),
    ("entitlements.get_premium_customer", (), {}),
    (
        "events.get_app_events",
        ("net",),
        {"page_size": 1, "timestamp": "t", "parent": _PLACEHOLDER_PARENT},
    ),
    ("events.get_network_scan", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "events.get_channel_utilization",
        ("net",),
        {
            "start": "s",
            "end": "e",
            "busy_threshold": 1,
            "eero_id": 1,
            "band": "b",
            "granularity": 5,
            "gap_data_placeholder": -1,
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    ("permissions.get_permissions", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("notifications.get_settings", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("notifications.set_settings", ("net", {}), {"parent": _PLACEHOLDER_PARENT}),
    ("notifications.has_unread", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("notifications.mark_read", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("notifications.get_history", ("net",), {"timestamp": "t", "parent": _PLACEHOLDER_PARENT}),
    ("notifications.set_push_settings", ({},), {}),
    ("dns_policies.get_advanced_content_filter", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "dns_policies.allow_domain",
        ("net", "example.test"),
        {
            "add_cname": True,
            "reason_to_allow": 1,
            "is_delete": False,
            "keep_profiles": [],
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    ("dns_policies.allow_cnames", ("net", []), {"parent": _PLACEHOLDER_PARENT}),
    (
        "dns_policies.block_domain",
        ("net", "example.test"),
        {"is_delete": False, "keep_profiles": [], "parent": _PLACEHOLDER_PARENT},
    ),
    (
        "dns_policies.allow_domain_for_profiles",
        ("net", "example.test"),
        {
            "profiles": [],
            "override": True,
            "add_cname": True,
            "reason_to_allow": 1,
            "is_delete": False,
            "parent": _PLACEHOLDER_PARENT,
        },
    ),
    (
        "dns_policies.allow_cnames_for_profiles",
        ("net", []),
        {"profiles": [], "parent": _PLACEHOLDER_PARENT},
    ),
    (
        "dns_policies.block_domain_for_profiles",
        ("net", "example.test"),
        {"profiles": [], "is_delete": False, "override": True, "parent": _PLACEHOLDER_PARENT},
    ),
    ("dns_policies.get_profile_applications", ("net", "profile"), {}),
    ("dns_policies.set_profile_blocked_applications", ("net", "profile", []), {}),
    ("dns_policies.get_profile_dns_policies", ("net", "profile"), {}),
    ("dns_policies.set_profile_content_filters", ("net", "profile", {}), {}),
    ("members.get_members", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("members.get_invites", ("net",), {}),
    ("members.create_invite", ("net",), {"role": "admin"}),
    ("members.update_invite", ("net", "invite"), {"invite_nickname": "n"}),
    ("members.delete_invite", ("net", "invite"), {}),
    ("members.respond_to_invite", ("net",), {"accept": True, "invite_id": "i", "invite_code": "c"}),
    ("members.cancel_pending_admin", ("net",), {}),
    ("members.promote_member", ("net", "member"), {}),
    ("members.remove_admin", ("net", "user"), {}),
    ("members.query_invite", ("code",), {}),
    ("account.set_name", ("name",), {}),
    ("account.set_email", ("mail",), {}),
    ("account.verify_email", ("code",), {}),
    ("account.set_phone", ("phone",), {}),
    ("account.verify_phone", ("code",), {}),
    ("account.set_consents", (), {"marketing_emails": True}),
    ("account.get_sms_countries", (), {}),
    (
        "dhcp.set_dhcp",
        ("net",),
        {"mode": "m", "custom": {}, "custom_v2": {}, "parent": _PLACEHOLDER_PARENT},
    ),
    ("dhcp.set_connection_mode", ("net", "mode"), {"parent": _PLACEHOLDER_PARENT}),
    ("dhcp.set_nat_port_randomization", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("dhcp.set_pppoe", ("serial",), {"username": "u", "password": "p"}),
    ("wpa3.get_wpa3_per_band", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "wpa3.set_wpa3_per_band",
        ("net",),
        {"band_2_4_ghz": "WPA3", "band_5_ghz": "WPA3", "parent": _PLACEHOLDER_PARENT},
    ),
    ("security.set_mlo_mode", ("net", "multi"), {"parent": _PLACEHOLDER_PARENT}),
    ("security.get_fast_transition", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_fast_transition", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_passpoint_enabled", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    ("security.set_proxied_nodes", ("net", True), {"parent": _PLACEHOLDER_PARENT}),
    (
        "power_saving.set_power_saving",
        ("net",),
        {"enable": True, "power_saving_schedule_enabled": True, "parent": _PLACEHOLDER_PARENT},
    ),
    ("power_saving.get_schedules", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    (
        "power_saving.create_schedule",
        ("net",),
        {"name": "n", "days": [], "start_time": "s", "end_time": "e", "enabled": True},
    ),
    (
        "power_saving.update_schedule",
        ("net", "schedule"),
        {"name": "n", "days": [], "start_time": "s", "end_time": "e", "enabled": True},
    ),
    ("power_saving.delete_schedule", ("net", "schedule"), {}),
    ("ddns.enable", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("ddns.disable", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("backup_access_points.list", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("backup_access_points.add", ("net",), {"ssid": "s", "password": "p", "uuid": "u"}),
    (
        "backup_access_points.update",
        ("net", "backup"),
        {
            "ssid": "s",
            "password": "p",
            "enabled": True,
            "uuid": "u",
            "connectivity": {},
            "created": "c",
            "last_updated_at": "l",
        },
    ),
    ("backup_access_points.delete_backup_access_point", ("net", "backup"), {}),
    ("backup_access_points.rearrange", ("net", []), {}),
    ("backup_access_points.discover_ssids", ("net",), {}),
    ("backup_access_points.start_ssid_discovery", ("net",), {}),
    ("backup_access_points.connectivity_check", ("net",), {}),
    ("subnets.get_config", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("subnets.set_config", ("net", {}), {}),
    ("subnets.delete_subnet", ("net", "type"), {}),
    ("subnets.set_content_filters", ("net", {}), {}),
    ("subnets.get_content_filters", ("net", "subnet"), {}),
    ("wan.get_multistaticip", ("net",), {"parent": _PLACEHOLDER_PARENT}),
    ("wan.set_multistaticip", ("net", {}), {}),
    ("wan.set_secondary_wan_config", ("net", {}), {}),
    ("wan.set_device_secondary_wan_access", ("net", "aabbccddeeff"), {"deny": True}),
    ("eeros.node_action", ("eero", "POWER_CYCLE_ALL_PORTS"), {"parent": _PLACEHOLDER_PARENT}),
    ("eeros.port_action", ("eero", "1", "ENABLE_DATA"), {}),
    ("eeros.led_cycle", ("serial",), {"colors": [], "duration": "1", "time_per_color": "1"}),
    ("eeros.nightlight_override", ("eero",), {"brightness_percentage": 50}),
    ("eeros.get_eero_support", ("serial",), {}),
]

#: EeroClient wrapper → the domain call it forwards to (dotted path).
PHASE4_WRAPPERS = {
    "get_entitlement_features": "entitlements.get_features",
    "get_upsell_features": "entitlements.get_upsell_features",
    "get_model_capabilities": "entitlements.get_model_capabilities",
    "get_premium_customer": "entitlements.get_premium_customer",
    "get_app_events": "events.get_app_events",
    "get_network_scan": "events.get_network_scan",
    "get_channel_utilization": "events.get_channel_utilization",
    "get_permissions": "permissions.get_permissions",
    "get_notification_settings": "notifications.get_settings",
    "set_notification_settings": "notifications.set_settings",
    "has_unread_notifications": "notifications.has_unread",
    "mark_notifications_read": "notifications.mark_read",
    "get_notification_history": "notifications.get_history",
    "set_push_settings": "notifications.set_push_settings",
    "get_advanced_content_filter": "dns_policies.get_advanced_content_filter",
    "allow_domain": "dns_policies.allow_domain",
    "allow_cnames": "dns_policies.allow_cnames",
    "block_domain": "dns_policies.block_domain",
    "allow_domain_for_profiles": "dns_policies.allow_domain_for_profiles",
    "allow_cnames_for_profiles": "dns_policies.allow_cnames_for_profiles",
    "block_domain_for_profiles": "dns_policies.block_domain_for_profiles",
    "get_dns_policy_applications": "dns_policies.get_profile_applications",
    "set_profile_blocked_applications": "dns_policies.set_profile_blocked_applications",
    "get_profile_dns_policies": "dns_policies.get_profile_dns_policies",
    "set_profile_content_filters": "dns_policies.set_profile_content_filters",
    "get_members": "members.get_members",
    "get_invites": "members.get_invites",
    "create_invite": "members.create_invite",
    "update_invite": "members.update_invite",
    "delete_invite": "members.delete_invite",
    "respond_to_invite": "members.respond_to_invite",
    "cancel_pending_admin": "members.cancel_pending_admin",
    "promote_member": "members.promote_member",
    "remove_admin": "members.remove_admin",
    "query_invite": "members.query_invite",
    "set_account_name": "account.set_name",
    "set_account_email": "account.set_email",
    "verify_account_email": "account.verify_email",
    "set_account_phone": "account.set_phone",
    "verify_account_phone": "account.verify_phone",
    "set_account_consents": "account.set_consents",
    "get_sms_countries": "account.get_sms_countries",
    "set_dhcp": "dhcp.set_dhcp",
    "set_connection_mode": "dhcp.set_connection_mode",
    "set_nat_port_randomization": "dhcp.set_nat_port_randomization",
    "set_pppoe": "dhcp.set_pppoe",
    "get_wpa3_per_band": "wpa3.get_wpa3_per_band",
    "set_wpa3_per_band": "wpa3.set_wpa3_per_band",
    "set_mlo_mode": "security.set_mlo_mode",
    "get_fast_transition": "security.get_fast_transition",
    "set_fast_transition": "security.set_fast_transition",
    "set_passpoint_enabled": "security.set_passpoint_enabled",
    "set_proxied_nodes": "security.set_proxied_nodes",
    "set_power_saving": "power_saving.set_power_saving",
    "get_power_saving_schedules": "power_saving.get_schedules",
    "create_power_saving_schedule": "power_saving.create_schedule",
    "update_power_saving_schedule": "power_saving.update_schedule",
    "delete_power_saving_schedule": "power_saving.delete_schedule",
    "enable_ddns": "ddns.enable",
    "disable_ddns": "ddns.disable",
    "list_backup_access_points": "backup_access_points.list",
    "add_backup_access_point": "backup_access_points.add",
    "update_backup_access_point": "backup_access_points.update",
    "delete_backup_access_point": "backup_access_points.delete_backup_access_point",
    "rearrange_backup_access_points": "backup_access_points.rearrange",
    "discover_backup_ssids": "backup_access_points.discover_ssids",
    "start_backup_ssid_discovery": "backup_access_points.start_ssid_discovery",
    "backup_connectivity_check": "backup_access_points.connectivity_check",
    "get_subnets_config": "subnets.get_config",
    "set_subnets_config": "subnets.set_config",
    "delete_subnet": "subnets.delete_subnet",
    "set_subnet_content_filters": "subnets.set_content_filters",
    "get_subnet_content_filters": "subnets.get_content_filters",
    "get_multistaticip": "wan.get_multistaticip",
    "set_multistaticip": "wan.set_multistaticip",
    "set_secondary_wan_config": "wan.set_secondary_wan_config",
    "set_device_secondary_wan_access": "wan.set_device_secondary_wan_access",
    "node_action": "eeros.node_action",
    "port_action": "eeros.port_action",
    "led_cycle": "eeros.led_cycle",
    "nightlight_override": "eeros.nightlight_override",
    "get_eero_support": "eeros.get_eero_support",
}


class TestPhase4WrapperBindings:
    """Every Phase 4 wrapper forwards to a real domain method with a valid call shape."""

    @pytest.fixture
    def api(self):
        """A real EeroAPI so the bound methods are the real signatures."""
        from eero.api import EeroAPI

        return EeroAPI(use_keyring=False)

    @pytest.mark.parametrize(
        "shape", PHASE4_DOMAIN_CALL_SHAPES, ids=[s[0] for s in PHASE4_DOMAIN_CALL_SHAPES]
    )
    def test_call_shape_binds_to_the_real_domain_signature(self, api, shape):
        """The forwarded call binds against the real domain method (no missing or renamed method)."""
        path, args, kwargs = shape
        *attrs, method_name = path.split(".")
        target = api
        for attr in attrs:
            target = getattr(target, attr)
        method = getattr(target, method_name)

        inspect.signature(method).bind(*args, **kwargs)

    def test_every_wrapper_exists_and_its_target_is_in_the_shape_table(self):
        """Each listed wrapper exists on EeroClient and its target has a binding entry."""
        client = EeroClient()
        shapes = {shape[0] for shape in PHASE4_DOMAIN_CALL_SHAPES}

        for wrapper, target in PHASE4_WRAPPERS.items():
            assert callable(getattr(client, wrapper)), wrapper
            assert target in shapes, target

    @pytest.mark.parametrize(
        ("wrapper", "args", "kwargs", "bucket"),
        [
            ("set_notification_settings", ({},), {}, "network"),
            ("allow_domain", ("example.test",), {}, "network"),
            ("set_dhcp", (), {"mode": "automatic"}, "network"),
            ("set_mlo_mode", ("multi",), {}, "network"),
            ("set_power_saving", (), {"enable": True}, "network"),
            ("enable_ddns", (), {}, "network"),
            ("set_subnets_config", ({},), {}, "network"),
            ("set_multistaticip", ({},), {}, "network"),
            ("node_action", ("eero_1", "POWER_CYCLE_ALL_PORTS"), {}, "eeros"),
        ],
    )
    @pytest.mark.asyncio
    async def test_write_wrappers_invalidate_their_cache_bucket(
        self, wrapper, args, kwargs, bucket
    ):
        """A write wrapper drops the cached entry for the bucket it changes."""
        client = EeroClient()
        client._api = MagicMock()
        target = PHASE4_WRAPPERS[wrapper]
        domain, method = target.split(".")
        setattr(getattr(client._api, domain), method, AsyncMock(return_value={"meta": {}}))
        subkey = "network_123_eeros" if bucket == "eeros" else "network_123"
        client._update_cache(bucket, subkey, {"meta": {"code": 200}, "data": {}})

        await getattr(client, wrapper)(*args, **kwargs, network_id="network_123")

        assert client._get_from_cache(bucket, subkey) is None

    @pytest.mark.asyncio
    async def test_parent_is_passed_when_the_network_is_cached(self):
        """A network-scoped wrapper passes the cached envelope as parent."""
        client = EeroClient()
        client._api = MagicMock()
        client._api.permissions.get_permissions = AsyncMock(return_value={"meta": {}})
        envelope = {"meta": {"code": 200}, "data": {"url": "/2.2/networks/network_123"}}
        client._update_cache("network", "network_123", envelope)

        await client.get_permissions(network_id="network_123")

        client._api.permissions.get_permissions.assert_awaited_once_with(
            "network_123", parent=envelope
        )


# ========================== Missing-methods facade wrappers ==========================
#
# Wrappers over the domain methods added for issue #172 and its siblings. The
# network-scoped ones share a contract (argument forwarding, ``parent``
# precedence, network resolution, untouched return value) that is checked once
# per wrapper by `TestNetworkScopedWrapperContract`; each family class below
# then covers what is specific to it: cache invalidation and the
# uncharacterised-write warning.

#: A distinctive envelope each stubbed domain method returns, so a wrapper that
#: copies or reshapes its result fails an identity check.
_DOMAIN_ENVELOPE: Dict[str, Any] = {
    "meta": {"code": 200},
    "data": {"next_burst": "2026-10-17T10:00:00Z"},
}
#: The envelope a caller supplies explicitly as ``parent``.
_CALLER_PARENT: Dict[str, Any] = {
    "meta": {"code": 200},
    "data": {"url": "/2.3/networks/caller_supplied"},
}


def _cached_network_envelope() -> Dict[str, Any]:
    """A fresh copy of the envelope seeded into the facade's network cache."""
    return {"meta": {"code": 200}, "data": {"url": "/2.2/networks/network_123"}}


def _seed(client: EeroClient, bucket: str, key: str, data: Any = None) -> None:
    """Put a fresh entry into one cache bucket of ``client``."""
    client._cache[bucket][key] = {
        "data": {} if data is None else data,
        "timestamp": time.monotonic(),
    }


def _seed_cached_network(client: EeroClient) -> None:
    """Cache a network envelope the way ``get_network`` would."""
    _seed(client, "network", "network_123", _cached_network_envelope())


def _stub_domain(client: EeroClient, path: str, return_value: Any = None) -> AsyncMock:
    """Replace one domain method (``"blacklist.add_to_blacklist"``) with an AsyncMock."""
    owner_path, method_name = path.rsplit(".", 1)
    owner: Any = client._api
    for attr in owner_path.split("."):
        owner = getattr(owner, attr)
    stub = AsyncMock(return_value=_DOMAIN_ENVELOPE if return_value is None else return_value)
    setattr(owner, method_name, stub)
    return stub


@pytest.fixture
def wrapper_client(mock_session):
    """A client with a preferred network, and discovery stubbed to prove it is not used."""
    client = EeroClient(session=mock_session)
    client._preferred_network_id = "network_123"
    client._api.networks.get_networks = AsyncMock()
    return client


@pytest.fixture
def real_domain_client(wrapper_client, mock_session):
    """A client whose domain methods are REAL, running against the mocked transport.

    Only the HTTP session (``mock_session.request``) and the auth token are
    faked, so the domain method's own behaviour -- including the
    uncharacterised-write warning -- runs for real.
    """
    wrapper_client._api.auth.get_auth_token = AsyncMock(return_value="tok")
    return wrapper_client


#: (facade method, facade args, facade kwargs, domain method, domain args after
#: the network id, domain kwargs other than ``parent``)
NETWORK_WRAPPER_CASES = [
    pytest.param(
        "create_burst_reporter",
        (),
        {},
        "burst_reporters.create_burst_reporter",
        (),
        {},
        id="create_burst_reporter",
    ),
    pytest.param("reboot_network", (), {}, "networks.reboot_network", (), {}, id="reboot_network"),
    pytest.param(
        "add_to_blacklist",
        ("aa:bb:cc:11:22:33",),
        {},
        "blacklist.add_to_blacklist",
        ("aa:bb:cc:11:22:33",),
        {},
        id="add_to_blacklist",
    ),
    pytest.param(
        "remove_from_blacklist",
        ("aabbcc112233",),
        {},
        "blacklist.remove_from_blacklist",
        ("aabbcc112233",),
        {},
        id="remove_from_blacklist",
    ),
    pytest.param(
        "request_support",
        ({"subject": "slow wi-fi"},),
        {},
        "support.request_support",
        ({"subject": "slow wi-fi"},),
        {},
        id="request_support",
    ),
    pytest.param(
        "set_ipv6_upstream",
        (True,),
        {},
        "security.set_ipv6_upstream",
        (True,),
        {},
        id="set_ipv6_upstream",
    ),
    pytest.param(
        "set_network_ad_block",
        (True,),
        {"profiles": ["profile_1"]},
        "dns_policies.set_network_ad_block",
        (True,),
        {"profiles": ["profile_1"]},
        id="set_network_ad_block",
    ),
    pytest.param(
        "set_network_block_malware",
        (False,),
        {},
        "dns_policies.set_network_block_malware",
        (False,),
        {},
        id="set_network_block_malware",
    ),
]


@pytest.mark.parametrize(
    "name, args, kwargs, path, domain_args, domain_kwargs", NETWORK_WRAPPER_CASES
)
class TestNetworkScopedWrapperContract:
    """What every network-scoped, ``parent``-aware wrapper promises."""

    async def test_explicit_parent_is_forwarded_unchanged(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """A caller's ``parent`` wins over a fresh cached envelope and is passed as-is."""
        stub = _stub_domain(wrapper_client, path)
        _seed_cached_network(wrapper_client)

        await getattr(wrapper_client, name)(*args, parent=_CALLER_PARENT, **kwargs)

        stub.assert_awaited_once_with(
            "network_123", *domain_args, **domain_kwargs, parent=_CALLER_PARENT
        )
        assert stub.await_args.kwargs["parent"] is _CALLER_PARENT

    async def test_cached_envelope_is_the_fallback_parent(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """Without a ``parent``, the cached network envelope is forwarded."""
        stub = _stub_domain(wrapper_client, path)
        _seed_cached_network(wrapper_client)

        await getattr(wrapper_client, name)(*args, **kwargs)

        stub.assert_awaited_once_with(
            "network_123", *domain_args, **domain_kwargs, parent=_cached_network_envelope()
        )

    async def test_no_parent_kwarg_when_nothing_is_cached(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """With no caller envelope and no cache, ``parent`` is left out entirely."""
        stub = _stub_domain(wrapper_client, path)

        await getattr(wrapper_client, name)(*args, **kwargs)

        stub.assert_awaited_once_with("network_123", *domain_args, **domain_kwargs)
        assert "parent" not in stub.await_args.kwargs

    async def test_network_id_is_the_last_positional_parameter(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """A ``network_id`` after the wrapper's own arguments overrides the preferred one."""
        stub = _stub_domain(wrapper_client, path)
        _seed_cached_network(wrapper_client)  # cached for network_123 only

        await getattr(wrapper_client, name)(*args, "network_456", **kwargs)

        # network_456 has no cached envelope, so none is forwarded.
        stub.assert_awaited_once_with("network_456", *domain_args, **domain_kwargs)

    async def test_without_a_network_raises_and_does_not_discover(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """No network id and no preferred network is an error, without a ``get_networks`` call."""
        stub = _stub_domain(wrapper_client, path)
        wrapper_client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await getattr(wrapper_client, name)(*args, **kwargs)

        wrapper_client._api.networks.get_networks.assert_not_called()
        stub.assert_not_called()

    async def test_returns_the_domain_envelope_untouched(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """The wrapper returns exactly the object the domain method returned."""
        _stub_domain(wrapper_client, path)

        result = await getattr(wrapper_client, name)(*args, **kwargs)

        assert result is _DOMAIN_ENVELOPE

    async def test_domain_errors_propagate(
        self, wrapper_client, name, args, kwargs, path, domain_args, domain_kwargs
    ):
        """An error from the domain method is not swallowed."""
        stub = _stub_domain(wrapper_client, path)
        stub.side_effect = EeroAPIException(500, "boom")

        with pytest.raises(EeroAPIException):
            await getattr(wrapper_client, name)(*args, **kwargs)


# ========================== _network_parent_kwargs_or ==========================


class TestNetworkParentKwargsOr:
    """The helper that prefers a caller's ``parent`` over the cached envelope."""

    def test_caller_parent_is_forwarded_as_the_same_object(self):
        """A supplied envelope is returned by identity, even with a cache entry present."""
        client = EeroClient()
        _seed_cached_network(client)

        assert client._network_parent_kwargs_or("network_123", _CALLER_PARENT) == {
            "parent": _CALLER_PARENT
        }
        assert client._network_parent_kwargs_or("network_123", _CALLER_PARENT)["parent"] is (
            _CALLER_PARENT
        )

    def test_empty_mapping_counts_as_supplied(self):
        """Only ``None`` means "not supplied": an empty envelope is still forwarded."""
        client = EeroClient()
        _seed_cached_network(client)
        empty: Dict[str, Any] = {}

        assert client._network_parent_kwargs_or("network_123", empty)["parent"] is empty

    def test_falls_back_to_the_cached_envelope(self):
        """With no caller envelope, the fresh cached network envelope is used."""
        client = EeroClient()
        _seed_cached_network(client)

        assert client._network_parent_kwargs_or("network_123", None) == {
            "parent": _cached_network_envelope()
        }

    def test_empty_when_nothing_is_cached(self):
        """With no caller envelope and no cache, no kwarg is produced."""
        assert EeroClient()._network_parent_kwargs_or("network_123", None) == {}


# ========================== Burst reporter ==========================


class TestBurstReporterWrapper:
    """EeroClient.create_burst_reporter."""

    def test_does_not_expose_reporter_data(self):
        """The deprecated body parameter is not part of the facade."""
        params = inspect.signature(EeroClient.create_burst_reporter).parameters

        assert "reporter_data" not in params
        assert params["parent"].kind is inspect.Parameter.KEYWORD_ONLY

    async def test_returns_next_burst_envelope_untouched(self, wrapper_client):
        """The ``data.next_burst`` envelope reaches the caller as received."""
        stub = _stub_domain(wrapper_client, "burst_reporters.create_burst_reporter")

        result = await wrapper_client.create_burst_reporter()

        assert result == {"meta": {"code": 200}, "data": {"next_burst": "2026-10-17T10:00:00Z"}}
        assert result is stub.return_value

    async def test_invalidates_the_device_list_only(self, wrapper_client):
        """The network's device list is dropped; single devices and other networks stay."""
        _stub_domain(wrapper_client, "burst_reporters.create_burst_reporter")
        _seed(wrapper_client, "devices", "network_123_devices", [])
        _seed(wrapper_client, "devices", "network_123_dev_1")
        _seed(wrapper_client, "devices", "other_net_devices", [])

        await wrapper_client.create_burst_reporter()

        assert "network_123_devices" not in wrapper_client._cache["devices"]
        assert "network_123_dev_1" in wrapper_client._cache["devices"]
        assert "other_net_devices" in wrapper_client._cache["devices"]

    async def test_follow_up_get_devices_is_not_served_from_the_stale_cache(self, wrapper_client):
        """After a burst the next device read goes to the API instead of the cached list."""
        _stub_domain(wrapper_client, "burst_reporters.create_burst_reporter")
        fresh = {"meta": {"code": 200}, "data": [{"usage": {"down_mbps": 12.5}}]}
        wrapper_client._api.devices.get_devices = AsyncMock(return_value=fresh)
        _seed(wrapper_client, "devices", "network_123_devices", {"data": [], "meta": {}})

        await wrapper_client.create_burst_reporter()
        result = await wrapper_client.get_devices()

        assert result == fresh
        wrapper_client._api.devices.get_devices.assert_awaited_once()

    async def test_no_uncharacterised_warning(self, real_domain_client, mock_session, caplog):
        """The live-verified (2026-10-20) domain method logs no uncharacterised warning."""
        mock_session.request.return_value = create_mock_response(200, _DOMAIN_ENVELOPE)

        with caplog.at_level(logging.WARNING):
            result = await real_domain_client.create_burst_reporter()

        assert result == _DOMAIN_ENVELOPE
        assert not any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.args[1].endswith(
            "/2.2/networks/network_123/burst_reporters"
        )


# ========================== Reboot network ==========================


class TestRebootNetworkWrapper:
    """EeroClient.reboot_network."""

    async def test_invalidates_network_eeros_and_device_list(self, wrapper_client):
        """The network, its eeros and its device list are dropped; other networks stay."""
        _stub_domain(wrapper_client, "networks.reboot_network")
        _seed(wrapper_client, "network", "network_123")
        _seed(wrapper_client, "eeros", "network_123_eeros", [])
        _seed(wrapper_client, "devices", "network_123_devices", [])
        _seed(wrapper_client, "network", "other_net")
        _seed(wrapper_client, "eeros", "other_net_eeros", [])
        _seed(wrapper_client, "devices", "other_net_devices", [])

        await wrapper_client.reboot_network()

        assert "network_123" not in wrapper_client._cache["network"]
        assert "network_123_eeros" not in wrapper_client._cache["eeros"]
        assert "network_123_devices" not in wrapper_client._cache["devices"]
        assert "other_net" in wrapper_client._cache["network"]
        assert "other_net_eeros" in wrapper_client._cache["eeros"]
        assert "other_net_devices" in wrapper_client._cache["devices"]

    async def test_is_sent_exactly_once(self, wrapper_client):
        """The facade does not repeat the request on its own."""
        stub = _stub_domain(wrapper_client, "networks.reboot_network")

        await wrapper_client.reboot_network()

        assert stub.await_count == 1

    async def test_uncharacterised_warning_propagates(
        self, real_domain_client, mock_session, caplog
    ):
        """The real domain method's uncharacterised-write warning is still logged."""
        mock_session.request.return_value = create_mock_response(200, _DOMAIN_ENVELOPE)

        with caplog.at_level(logging.WARNING):
            result = await real_domain_client.reboot_network()

        assert result == _DOMAIN_ENVELOPE
        assert any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.args[1].endswith("/2.2/networks/network_123/reboot")


# ========================== Auth helpers ==========================


class TestAuthHelperWrappers:
    """EeroClient.resend_verification_code and EeroClient.clear_auth_data."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with a preferred network and an empty session."""
        client = EeroClient(session=mock_session)
        client.set_preferred_network("network_123")
        return client

    @pytest.mark.parametrize("outcome", [True, False])
    async def test_resend_returns_the_domain_result(self, client, outcome):
        """``True``/``False`` from the auth layer reach the caller."""
        client._api.auth.resend_verification_code = AsyncMock(return_value=outcome)

        result = await client.resend_verification_code()

        assert result is outcome
        client._api.auth.resend_verification_code.assert_awaited_once_with()

    async def test_resend_does_not_swallow_authentication_errors(self, client):
        """An error raised by the auth layer is re-raised, not turned into ``False``."""
        client._api.auth.resend_verification_code = AsyncMock(
            side_effect=EeroAuthenticationException("No session token available. Login first.")
        )

        with pytest.raises(EeroAuthenticationException, match="Login first"):
            await client.resend_verification_code()

    async def test_resend_without_a_pending_login_raises_before_any_request(
        self, client, mock_session
    ):
        """With the real auth method and no session token, nothing is sent."""
        assert client.is_authenticated is False

        with pytest.raises(EeroAuthenticationException):
            await client.resend_verification_code()

        mock_session.request.assert_not_called()

    async def test_resend_leaves_cache_and_preferred_network_alone(self, client):
        """Resending a code is not a session change."""
        client._api.auth.resend_verification_code = AsyncMock(return_value=True)
        _seed(client, "network", "network_123")

        await client.resend_verification_code()

        assert "network_123" in client._cache["network"]
        assert client.preferred_network_id == "network_123"

    async def test_clear_auth_data_calls_the_auth_layer_once(self, client):
        """The facade delegates the credential removal to the auth layer."""
        client._api.auth.clear_auth_data = AsyncMock()

        result = await client.clear_auth_data()

        assert result is None
        client._api.auth.clear_auth_data.assert_awaited_once_with()

    @pytest.mark.parametrize("explicit", [True, False], ids=["explicit", "discovered"])
    async def test_clear_auth_data_resets_preferred_network_and_cache(self, client, explicit):
        """Both an explicit and a discovered preferred network are forgotten, and the cache is emptied."""
        client._api.auth.clear_auth_data = AsyncMock()
        client._preferred_network_explicit = explicit
        _seed(client, "network", "network_123")
        _seed(client, "eeros", "network_123_eeros", [])
        _seed(client, "devices", "network_123_devices", [])
        _seed(client, "profiles", "network_123_profiles", [])
        client._update_cache("account", None, {"data": {"name": "acct"}})
        client._update_cache("networks", None, {"data": []})
        epoch = client._cache_epoch

        await client.clear_auth_data()

        assert client.preferred_network_id is None
        assert client._preferred_network_explicit is False
        for section in ("account", "networks"):
            assert section not in client._cache
            assert client._is_cache_valid(section) is False
            assert client._get_from_cache(section) is None
        for bucket in ("network", "eeros", "devices", "profiles"):
            assert client._cache[bucket] == {}
        assert client._cache_epoch > epoch

    async def test_clear_auth_data_is_reflected_in_client_auth_state(self, client, mock_session):
        """With the real auth method, only the storage backend faked, the facade reports cleared auth.

        ``is_authenticated`` and ``credentials_persisted`` come from the real
        in-memory credentials; the stored record's removal is the one thing
        mocked (``storage.clear``), and no HTTP request is made.
        """
        auth = client._api.auth
        auth._credentials.session_id = "tok"
        auth._last_persist_ok = False
        auth._storage.clear = AsyncMock()
        assert client.is_authenticated is True
        assert client.credentials_persisted is False

        await client.clear_auth_data()

        auth._storage.clear.assert_awaited_once_with()
        assert client.is_authenticated is False
        assert client.credentials_persisted is True
        assert client.preferred_network_id is None
        mock_session.request.assert_not_called()

    async def test_clear_auth_data_state_follows_a_mocked_auth_layer(self, client):
        """With the auth layer replaced by a stub that clears the token, the facade still resets itself."""

        async def clear() -> None:
            client._api.auth._credentials.session_id = None

        client._api.auth._credentials.session_id = "tok"
        client._api.auth.clear_auth_data = AsyncMock(side_effect=clear)

        await client.clear_auth_data()

        assert client.is_authenticated is False
        assert client.preferred_network_id is None


# ========================== Blacklist ==========================


class TestBlacklistWrappers:
    """EeroClient.add_to_blacklist and EeroClient.remove_from_blacklist."""

    @pytest.mark.parametrize(
        "wrapper, device",
        [
            ("add_to_blacklist", "aa:bb:cc:11:22:33"),
            ("remove_from_blacklist", "aa:bb:cc:11:22:33"),
            ("remove_from_blacklist", "aabbcc112233"),
        ],
    )
    async def test_invalidates_the_device_entry_and_list(self, wrapper_client, wrapper, device):
        """The device's cache entry (any MAC spelling) and the device list are dropped."""
        _stub_domain(wrapper_client, f"blacklist.{wrapper}")
        _seed(wrapper_client, "devices", "network_123_aabbcc112233")
        _seed(wrapper_client, "devices", "network_123_devices", [])
        _seed(wrapper_client, "devices", "network_123_ffeeddccbbaa")
        _seed(wrapper_client, "devices", "other_net_aabbcc112233")

        await getattr(wrapper_client, wrapper)(device)

        assert "network_123_aabbcc112233" not in wrapper_client._cache["devices"]
        assert "network_123_devices" not in wrapper_client._cache["devices"]
        assert "network_123_ffeeddccbbaa" in wrapper_client._cache["devices"]
        assert "other_net_aabbcc112233" in wrapper_client._cache["devices"]

    @pytest.mark.parametrize("wrapper", ["add_to_blacklist", "remove_from_blacklist"])
    async def test_does_not_touch_the_network_cache(self, wrapper_client, wrapper):
        """There is no blacklist cache and the network resource is unchanged."""
        _stub_domain(wrapper_client, f"blacklist.{wrapper}")
        _seed(wrapper_client, "network", "network_123")

        await getattr(wrapper_client, wrapper)("aa:bb:cc:11:22:33")

        assert "network_123" in wrapper_client._cache["network"]

    @pytest.mark.parametrize("wrapper", ["add_to_blacklist", "remove_from_blacklist"])
    async def test_does_not_go_through_the_device_alias(self, wrapper_client, wrapper):
        """The direct form calls the blacklist API, not ``devices.block_device``/``unblock_device``."""
        _stub_domain(wrapper_client, f"blacklist.{wrapper}")
        wrapper_client._api.devices.block_device = AsyncMock()
        wrapper_client._api.devices.unblock_device = AsyncMock()

        await getattr(wrapper_client, wrapper)("aa:bb:cc:11:22:33")

        wrapper_client._api.devices.block_device.assert_not_called()
        wrapper_client._api.devices.unblock_device.assert_not_called()


# ========================== Bedtime ==========================


class TestBedtimeWrappers:
    """EeroClient.set_weekday_bedtime and EeroClient.set_weekend_bedtime.

    ``parent`` is the PROFILE's envelope here, and the facade has no cached
    profile envelope to fall back to, so it never invents one.
    """

    WRAPPERS = pytest.mark.parametrize(
        "wrapper, days",
        [("set_weekday_bedtime", WEEKDAYS), ("set_weekend_bedtime", WEEKEND)],
    )

    @WRAPPERS
    async def test_forwards_arguments_positionally(self, wrapper_client, wrapper, days):
        """Profile, start and end follow the network id, in ``enable_bedtime``'s order."""
        stub = _stub_domain(wrapper_client, f"schedule.{wrapper}")

        result = await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00")

        stub.assert_awaited_once_with("network_123", "profile_1", "21:00", "07:00")
        assert result is _DOMAIN_ENVELOPE

    @WRAPPERS
    async def test_explicit_profile_parent_is_forwarded_unchanged(
        self, wrapper_client, wrapper, days
    ):
        """A caller's profile envelope is passed as-is."""
        stub = _stub_domain(wrapper_client, f"schedule.{wrapper}")

        await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00", parent=_CALLER_PARENT)

        stub.assert_awaited_once_with(
            "network_123", "profile_1", "21:00", "07:00", parent=_CALLER_PARENT
        )
        assert stub.await_args.kwargs["parent"] is _CALLER_PARENT

    @WRAPPERS
    async def test_never_substitutes_the_network_envelope_or_fetches_a_profile(
        self, wrapper_client, wrapper, days
    ):
        """A cached NETWORK envelope is not a profile envelope, and nothing is fetched."""
        stub = _stub_domain(wrapper_client, f"schedule.{wrapper}")
        wrapper_client._api.profiles.get_profile = AsyncMock()
        wrapper_client._api.profiles.get_profiles = AsyncMock()
        _seed_cached_network(wrapper_client)
        _seed(wrapper_client, "profiles", "network_123_profile_1", _CALLER_PARENT)

        await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00")

        assert "parent" not in stub.await_args.kwargs
        wrapper_client._api.profiles.get_profile.assert_not_called()
        wrapper_client._api.profiles.get_profiles.assert_not_called()

    @WRAPPERS
    async def test_network_id_is_the_last_positional_parameter(self, wrapper_client, wrapper, days):
        """An explicit ``network_id`` after the times overrides the preferred one."""
        stub = _stub_domain(wrapper_client, f"schedule.{wrapper}")

        await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00", "network_456")

        stub.assert_awaited_once_with("network_456", "profile_1", "21:00", "07:00")

    @WRAPPERS
    async def test_without_a_network_raises_and_does_not_discover(
        self, wrapper_client, wrapper, days
    ):
        """No network id and no preferred network is an error, without a ``get_networks`` call."""
        stub = _stub_domain(wrapper_client, f"schedule.{wrapper}")
        wrapper_client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00")

        wrapper_client._api.networks.get_networks.assert_not_called()
        stub.assert_not_called()

    @WRAPPERS
    async def test_invalidates_the_profile_and_the_profile_list(
        self, wrapper_client, wrapper, days
    ):
        """The profile's entry and the profiles list are dropped; other profiles stay."""
        _stub_domain(wrapper_client, f"schedule.{wrapper}")
        _seed(wrapper_client, "profiles", "network_123_profile_1")
        _seed(wrapper_client, "profiles", "network_123_profiles", [])
        _seed(wrapper_client, "profiles", "network_123_profile_2")
        _seed(wrapper_client, "profiles", "other_net_profile_1")

        await getattr(wrapper_client, wrapper)("profile_1", "21:00", "07:00")

        assert "network_123_profile_1" not in wrapper_client._cache["profiles"]
        assert "network_123_profiles" not in wrapper_client._cache["profiles"]
        assert "network_123_profile_2" in wrapper_client._cache["profiles"]
        assert "other_net_profile_1" in wrapper_client._cache["profiles"]

    @WRAPPERS
    async def test_real_domain_creates_one_schedule_with_the_day_set_and_does_not_warn(
        self, real_domain_client, mock_session, caplog, wrapper, days
    ):
        """The real domain method posts one schedule over the capitalised day set, silently."""
        mock_session.request.return_value = create_mock_response(200, _DOMAIN_ENVELOPE)

        with caplog.at_level(logging.WARNING):
            result = await getattr(real_domain_client, wrapper)("profile_1", "21:00", "07:00")

        assert result == _DOMAIN_ENVELOPE
        assert not any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.args[0] == "POST"
        payload = mock_session.request.call_args.kwargs["json"]
        assert payload["days"] == list(days)
        assert all(day[0].isupper() for day in payload["days"])
        assert (payload["start"], payload["end"]) == ("21:00", "07:00")


class TestScheduleWrappers:
    """EeroClient.get_schedules and EeroClient.update_schedule."""

    async def test_get_schedules_forwards_network_and_profile(self, wrapper_client):
        stub = _stub_domain(wrapper_client, "schedule.get_schedules")

        result = await wrapper_client.get_schedules("profile_1")

        stub.assert_awaited_once_with("network_123", "profile_1")
        assert result is _DOMAIN_ENVELOPE

    async def test_get_schedules_explicit_network_overrides_preferred(self, wrapper_client):
        stub = _stub_domain(wrapper_client, "schedule.get_schedules")

        await wrapper_client.get_schedules("profile_1", "network_456")

        stub.assert_awaited_once_with("network_456", "profile_1")

    async def test_update_schedule_forwards_only_what_the_caller_supplied(self, wrapper_client):
        stub = _stub_domain(wrapper_client, "schedule.update_schedule")
        target = {"url": "/2.2/networks/n/profiles/p/schedules/s"}

        result = await wrapper_client.update_schedule(target, name="Renamed")

        stub.assert_awaited_once_with(
            target, name="Renamed", days=None, start=None, end=None, enabled=None
        )
        assert stub.await_args.args[0] is target
        assert result is _DOMAIN_ENVELOPE

    async def test_update_schedule_forwards_every_field(self, wrapper_client):
        stub = _stub_domain(wrapper_client, "schedule.update_schedule")

        await wrapper_client.update_schedule(
            "/2.2/networks/n/profiles/p/schedules/s",
            name="N",
            days=["monday"],
            start="20:00",
            end="06:00",
            enabled=False,
        )

        stub.assert_awaited_once_with(
            "/2.2/networks/n/profiles/p/schedules/s",
            name="N",
            days=["monday"],
            start="20:00",
            end="06:00",
            enabled=False,
        )

    async def test_real_domain_get_schedules_reads_the_profile_not_the_collection(
        self, real_domain_client, mock_session
    ):
        profile_path = "/2.2/networks/network_123/profiles/profile_1"
        mock_session.request.return_value = create_mock_response(
            200,
            {"meta": {"code": 200}, "data": {"url": profile_path, "schedule": [{"url": "u"}]}},
        )

        result = await real_domain_client.get_schedules("profile_1")

        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.args[:2] == (
            "GET",
            f"https://api-user.e2ro.com{profile_path}",
        )
        assert result == {"meta": {"code": 200}, "data": [{"url": "u"}]}


# ========================== Request support ==========================


class TestRequestSupportWrapper:
    """EeroClient.request_support."""

    async def test_body_is_forwarded_as_the_same_object(self, wrapper_client):
        """The request body reaches the domain method unchanged and unvalidated."""
        stub = _stub_domain(wrapper_client, "support.request_support")
        body = {"free_form": object(), "nested": {"anything": [1, 2, 3]}}

        await wrapper_client.request_support(body)

        assert stub.await_args.args[1] is body

    async def test_leaves_every_cache_bucket_alone(self, wrapper_client):
        """Asking for support changes nothing that is cached."""
        _stub_domain(wrapper_client, "support.request_support")
        _seed(wrapper_client, "network", "network_123")
        _seed(wrapper_client, "eeros", "network_123_eeros", [])
        _seed(wrapper_client, "devices", "network_123_devices", [])
        _seed(wrapper_client, "profiles", "network_123_profiles", [])

        await wrapper_client.request_support({})

        assert "network_123" in wrapper_client._cache["network"]
        assert "network_123_eeros" in wrapper_client._cache["eeros"]
        assert "network_123_devices" in wrapper_client._cache["devices"]
        assert "network_123_profiles" in wrapper_client._cache["profiles"]

    async def test_uncharacterised_warning_propagates(
        self, real_domain_client, mock_session, caplog
    ):
        """The real domain method's uncharacterised-write warning is still logged."""
        mock_session.request.return_value = create_mock_response(200, _DOMAIN_ENVELOPE)

        with caplog.at_level(logging.WARNING):
            result = await real_domain_client.request_support({"subject": "slow wi-fi"})

        assert result == _DOMAIN_ENVELOPE
        assert any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.kwargs["json"] == {"subject": "slow wi-fi"}


# ========================== IPv6 upstream ==========================


class TestIpv6UpstreamWrapper:
    """EeroClient.set_ipv6_upstream."""

    @pytest.mark.parametrize("enabled", [True, False])
    async def test_forwards_the_flag_without_touching_set_ipv6(self, wrapper_client, enabled):
        """Only the upstream write is issued; the both-flags ``set_ipv6`` is not called."""
        stub = _stub_domain(wrapper_client, "security.set_ipv6_upstream")
        wrapper_client._api.security.set_ipv6 = AsyncMock()

        await wrapper_client.set_ipv6_upstream(enabled)

        stub.assert_awaited_once_with("network_123", enabled)
        wrapper_client._api.security.set_ipv6.assert_not_called()

    async def test_invalidates_only_the_network_cache(self, wrapper_client):
        """The network entry is dropped; eeros and devices are untouched."""
        _stub_domain(wrapper_client, "security.set_ipv6_upstream")
        _seed(wrapper_client, "network", "network_123")
        _seed(wrapper_client, "eeros", "network_123_eeros", [])
        _seed(wrapper_client, "devices", "network_123_devices", [])

        await wrapper_client.set_ipv6_upstream(True)

        assert "network_123" not in wrapper_client._cache["network"]
        assert "network_123_eeros" in wrapper_client._cache["eeros"]
        assert "network_123_devices" in wrapper_client._cache["devices"]

    async def test_uncharacterised_warning_propagates(
        self, real_domain_client, mock_session, caplog
    ):
        """The real domain method's uncharacterised-write warning is still logged."""
        mock_session.request.return_value = create_mock_response(200, _DOMAIN_ENVELOPE)

        with caplog.at_level(logging.WARNING):
            result = await real_domain_client.set_ipv6_upstream(True)

        assert result == _DOMAIN_ENVELOPE
        assert any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.kwargs["json"] == {"ipv6_upstream": True}


# ========================== Eeros data usage ==========================


class TestEerosDataUsageWrapper:
    """EeroClient.get_eeros_data_usage."""

    async def test_forwards_window_and_options_by_keyword(self, wrapper_client):
        """start, end, cadence, timezone and timeout all reach the domain method."""
        stub = _stub_domain(wrapper_client, "data_usage.get_eeros_usage")
        timeout = aiohttp.ClientTimeout(total=5)

        result = await wrapper_client.get_eeros_data_usage(
            start="2026-10-01T00:00:00Z",
            end="2026-10-02T00:00:00Z",
            cadence="hourly",
            timezone="Europe/London",
            timeout=timeout,
        )

        stub.assert_awaited_once_with(
            "network_123",
            start="2026-10-01T00:00:00Z",
            end="2026-10-02T00:00:00Z",
            cadence="hourly",
            timezone="Europe/London",
            timeout=timeout,
        )
        assert stub.await_args.kwargs["timeout"] is timeout
        assert result is _DOMAIN_ENVELOPE

    async def test_timezone_and_timeout_default_to_none(self, wrapper_client):
        """Omitted options are forwarded as ``None``, and no ``parent`` is passed."""
        stub = _stub_domain(wrapper_client, "data_usage.get_eeros_usage")
        _seed_cached_network(wrapper_client)

        await wrapper_client.get_eeros_data_usage(start="s", end="e", cadence="daily")

        stub.assert_awaited_once_with(
            "network_123", start="s", end="e", cadence="daily", timezone=None, timeout=None
        )

    async def test_explicit_network_id_wins(self, wrapper_client):
        """A positional ``network_id`` overrides the preferred network."""
        stub = _stub_domain(wrapper_client, "data_usage.get_eeros_usage")

        await wrapper_client.get_eeros_data_usage(
            "network_456", start="s", end="e", cadence="daily"
        )

        assert stub.await_args.args == ("network_456",)

    async def test_without_a_network_raises_and_does_not_discover(self, wrapper_client):
        """No network id and no preferred network is an error, without a ``get_networks`` call."""
        stub = _stub_domain(wrapper_client, "data_usage.get_eeros_usage")
        wrapper_client._preferred_network_id = None

        with pytest.raises(EeroException, match="No network ID"):
            await wrapper_client.get_eeros_data_usage(start="s", end="e", cadence="daily")

        wrapper_client._api.networks.get_networks.assert_not_called()
        stub.assert_not_called()

    async def test_is_not_cached_and_does_not_invalidate(self, wrapper_client):
        """Every call hits the domain method, and existing cache entries stay."""
        stub = _stub_domain(wrapper_client, "data_usage.get_eeros_usage")
        _seed(wrapper_client, "network", "network_123")
        _seed(wrapper_client, "eeros", "network_123_eeros", [])

        await wrapper_client.get_eeros_data_usage(start="s", end="e", cadence="daily")
        await wrapper_client.get_eeros_data_usage(start="s", end="e", cadence="daily")

        assert stub.await_count == 2
        assert "network_123" in wrapper_client._cache["network"]
        assert "network_123_eeros" in wrapper_client._cache["eeros"]

    async def test_is_distinct_from_the_summary_wrapper(self, wrapper_client):
        """It calls ``get_eeros_usage``, not ``get_eeros_summary``."""
        _stub_domain(wrapper_client, "data_usage.get_eeros_usage")
        summary = _stub_domain(wrapper_client, "data_usage.get_eeros_summary")

        await wrapper_client.get_eeros_data_usage(start="s", end="e", cadence="daily")

        summary.assert_not_called()


# ========================== Network DNS policy switches ==========================


class TestNetworkDnsPolicyWrappers:
    """EeroClient.set_network_ad_block and EeroClient.set_network_block_malware."""

    @pytest.fixture
    def seeded(self, wrapper_client):
        """A client with a network, two profiles of it, a profiles list and another network's profile."""
        _seed_cached_network(wrapper_client)
        _seed(wrapper_client, "profiles", "network_123_profile_1")
        _seed(wrapper_client, "profiles", "network_123_profile_2")
        _seed(wrapper_client, "profiles", "network_123_profiles", [])
        _seed(wrapper_client, "profiles", "other_net_profile_1")
        return wrapper_client

    async def test_ad_block_without_profiles_sends_none_and_keeps_profile_caches(self, seeded):
        """The network-wide switch evicts the network entry only."""
        stub = _stub_domain(seeded, "dns_policies.set_network_ad_block")

        await seeded.set_network_ad_block(True)

        stub.assert_awaited_once_with(
            "network_123", True, profiles=None, parent=_cached_network_envelope()
        )
        assert "network_123" not in seeded._cache["network"]
        assert set(seeded._cache["profiles"]) == {
            "network_123_profile_1",
            "network_123_profile_2",
            "network_123_profiles",
            "other_net_profile_1",
        }

    @pytest.mark.parametrize("profiles", [["profile_1"], []], ids=["named", "empty-list"])
    async def test_ad_block_with_profiles_evicts_every_profile_of_the_network(
        self, seeded, profiles
    ):
        """A given ``profiles`` list (even empty) drops the network and all its cached profiles."""
        stub = _stub_domain(seeded, "dns_policies.set_network_ad_block")

        await seeded.set_network_ad_block(True, profiles=profiles)

        stub.assert_awaited_once_with(
            "network_123", True, profiles=profiles, parent=_cached_network_envelope()
        )
        assert stub.await_args.kwargs["profiles"] is profiles
        assert "network_123" not in seeded._cache["network"]
        assert set(seeded._cache["profiles"]) == {"other_net_profile_1"}

    async def test_block_malware_evicts_the_network_but_not_profiles(self, seeded):
        """Malware blocking is a network setting: profile caches stay."""
        stub = _stub_domain(seeded, "dns_policies.set_network_block_malware")

        await seeded.set_network_block_malware(True)

        stub.assert_awaited_once_with("network_123", True, parent=_cached_network_envelope())
        assert "network_123" not in seeded._cache["network"]
        assert len(seeded._cache["profiles"]) == 4

    @pytest.mark.parametrize(
        "wrapper, args",
        [("set_network_ad_block", (True,)), ("set_network_block_malware", (True,))],
    )
    async def test_premium_error_propagates_and_keeps_the_cache(self, seeded, wrapper, args):
        """A non-premium network surfaces its error and nothing is invalidated."""
        stub = _stub_domain(seeded, f"dns_policies.{wrapper}")
        stub.side_effect = EeroPremiumRequiredException("DNS policies")

        with pytest.raises(EeroPremiumRequiredException):
            await getattr(seeded, wrapper)(*args)

        assert "network_123" in seeded._cache["network"]

    async def test_ad_block_uncharacterised_warning_propagates(
        self, real_domain_client, mock_session, caplog
    ):
        """The real domain method's uncharacterised-write warning is still logged."""
        envelope = {"meta": {"code": 200}}
        mock_session.request.return_value = create_mock_response(200, envelope)

        with caplog.at_level(logging.WARNING):
            result = await real_domain_client.set_network_ad_block(True)

        assert result == envelope
        assert any("not been fully characterised" in m for m in caplog.messages)
        mock_session.request.assert_called_once()
        assert mock_session.request.call_args.args[1].endswith(
            "/networks/network_123/dns_policies/adblock"
        )
        assert mock_session.request.call_args.kwargs["json"] == {"enable": True}

    async def test_block_malware_sends_the_validated_body_key(
        self, real_domain_client, mock_session
    ):
        """The real domain method posts ``block_malware`` to ``dns_policies/network``."""
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await real_domain_client.set_network_block_malware(False)

        assert mock_session.request.call_args.args[1].endswith(
            "/networks/network_123/dns_policies/network"
        )
        assert mock_session.request.call_args.kwargs["json"] == {"block_malware": False}


class TestNetworkCacheKeyNormalisation:
    """The network cache is keyed on the bare id, whatever spelling the caller used."""

    PATH = "/2.2/networks/n1"

    @pytest.fixture
    def client(self, mock_session):
        """A client whose network read is stubbed to count fetches."""
        client = EeroClient(session=mock_session)
        client._api.networks.get_network = AsyncMock(return_value={"data": {"url": self.PATH}})
        return client

    async def test_read_by_bare_id_then_write_by_path_refetches(self, client):
        """A write naming the path evicts the entry cached under the bare id."""
        await client.get_network("n1")
        await client.get_network("n1")
        assert client._api.networks.get_network.await_count == 1

        client._invalidate_network_cache(self.PATH)

        await client.get_network("n1")
        assert client._api.networks.get_network.await_count == 2

    async def test_read_by_path_then_write_by_bare_id_refetches(self, client):
        """A write naming the bare id evicts the entry cached under the path."""
        await client.get_network(self.PATH)
        await client.get_network(self.PATH)
        assert client._api.networks.get_network.await_count == 1

        client._invalidate_network_cache("n1")

        await client.get_network(self.PATH)
        assert client._api.networks.get_network.await_count == 2

    async def test_spellings_share_one_entry(self, client):
        """Reads under either spelling hit one cache entry."""
        await client.get_network("n1")
        await client.get_network(self.PATH)

        assert client._api.networks.get_network.await_count == 1
        assert list(client._cache["network"]) == ["n1"]

    @pytest.mark.parametrize("spelling", ["n1", PATH, "https://api-user.e2ro.com/2.2/networks/n1"])
    async def test_parent_kwargs_find_the_envelope_for_every_spelling(self, client, spelling):
        """_network_parent_kwargs resolves the cached envelope for any spelling."""
        await client.get_network("n1")

        assert client._network_parent_kwargs(spelling) == {"parent": {"data": {"url": self.PATH}}}

    def test_parent_kwargs_empty_when_nothing_cached(self, client):
        """No cached envelope means no parent kwarg."""
        assert client._network_parent_kwargs(self.PATH) == {}


class TestProfileContentFilterWrappers:
    """EeroClient.get_profile_dns_policies and EeroClient.set_profile_content_filters."""

    @pytest.fixture
    def seeded(self, wrapper_client):
        """A client with a network, two profiles of it, a profiles list and another network's profile."""
        _seed_cached_network(wrapper_client)
        _seed(wrapper_client, "profiles", "network_123_profile_1")
        _seed(wrapper_client, "profiles", "network_123_profile_2")
        _seed(wrapper_client, "profiles", "network_123_profiles", [])
        _seed(wrapper_client, "profiles", "other_net_profile_1")
        return wrapper_client

    async def test_read_forwards_and_touches_no_cache(self, seeded):
        """The read forwards the resolved network and profile and evicts nothing."""
        stub = _stub_domain(seeded, "dns_policies.get_profile_dns_policies")

        result = await seeded.get_profile_dns_policies("profile_1")

        assert result == _DOMAIN_ENVELOPE
        stub.assert_awaited_once_with("network_123", "profile_1")
        assert "network_123" in seeded._cache["network"]
        assert len(seeded._cache["profiles"]) == 4

    async def test_read_honours_explicit_network_id(self, seeded):
        """An explicit network id wins over the preferred one."""
        stub = _stub_domain(seeded, "dns_policies.get_profile_dns_policies")

        await seeded.get_profile_dns_policies("profile_1", network_id="other_net")

        stub.assert_awaited_once_with("other_net", "profile_1")

    async def test_write_forwards_and_evicts_profile_list_and_network(self, seeded):
        """The write forwards the caller's mapping, then evicts the profile, list and network."""
        stub = _stub_domain(seeded, "dns_policies.set_profile_content_filters")
        filters = {"safe_search_enabled": True}

        result = await seeded.set_profile_content_filters("profile_1", filters)

        assert result == _DOMAIN_ENVELOPE
        stub.assert_awaited_once_with("network_123", "profile_1", filters)
        assert stub.await_args.args[2] is filters
        assert "network_123" not in seeded._cache["network"]
        assert set(seeded._cache["profiles"]) == {
            "network_123_profile_2",
            "other_net_profile_1",
        }

    async def test_write_honours_explicit_network_id(self, seeded):
        """An explicit network id is forwarded to the domain method."""
        stub = _stub_domain(seeded, "dns_policies.set_profile_content_filters")

        await seeded.set_profile_content_filters(
            "profile_1", {"block_gaming_content": False}, network_id="other_net"
        )

        stub.assert_awaited_once_with("other_net", "profile_1", {"block_gaming_content": False})

    @pytest.mark.parametrize(
        "error",
        [EeroPremiumRequiredException("DNS policies"), EeroValidationException("filters", "bad")],
        ids=["premium", "validation"],
    )
    async def test_write_error_propagates_and_still_invalidates_the_cache(self, seeded, error):
        """A failing write surfaces its error and still evicts the profile and network."""
        stub = _stub_domain(seeded, "dns_policies.set_profile_content_filters")
        stub.side_effect = error

        with pytest.raises(type(error)):
            await seeded.set_profile_content_filters("profile_1", {"safe_search_enabled": True})

        stub.assert_awaited_once()
        assert "network_123" not in seeded._cache["network"]
        assert set(seeded._cache["profiles"]) == {
            "network_123_profile_2",
            "other_net_profile_1",
        }

    async def test_timeout_after_applied_write_does_not_leave_stale_cache(self, seeded):
        """A timeout is not retried, propagates, and evicts the caches."""
        stub = _stub_domain(seeded, "dns_policies.set_profile_content_filters")
        stub.side_effect = asyncio.TimeoutError()

        with pytest.raises(asyncio.TimeoutError):
            await seeded.set_profile_content_filters("profile_1", {"safe_search_enabled": True})

        assert stub.await_count == 1
        assert "network_123" not in seeded._cache["network"]
        assert "network_123_profile_1" not in seeded._cache["profiles"]

    async def test_write_does_not_auto_discover_a_network(self, wrapper_client):
        """With no preferred network the wrappers raise rather than auto-discover."""
        wrapper_client._preferred_network_id = None
        stub = _stub_domain(wrapper_client, "dns_policies.set_profile_content_filters")

        with pytest.raises(EeroException):
            await wrapper_client.set_profile_content_filters(
                "profile_1", {"safe_search_enabled": True}
            )

        stub.assert_not_awaited()

    async def test_write_real_domain_posts_flat_body(self, real_domain_client, mock_session):
        """The real domain method posts the flat body to the profile's dns_policies URL."""
        mock_session.request.return_value = create_mock_response(200, {"meta": {"code": 200}})

        await real_domain_client.set_profile_content_filters(
            "profile_1", {"youtube_restricted": True}
        )

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1].endswith("/networks/network_123/dns_policies/profiles/profile_1")
        assert call_args.kwargs["json"] == {"youtube_restricted": True}


class TestEeroClientGetAccount:
    """Tests that get_account goes through the authenticated account API."""

    SESSION_REFRESH_BODY = {"meta": {"code": 401, "error": "error.session.refresh"}}

    @pytest.fixture
    def client(self, mock_session, monkeypatch):
        """A client whose session lookup and refresh are stubbed.

        The stubs are installed on the class before the client is built, since
        the account API binds the refresh hook and token provider at construction.
        """
        monkeypatch.setattr(
            AuthAPI, "get_auth_token", AsyncMock(side_effect=["stale_token", "new_token"])
        )
        monkeypatch.setattr(AuthAPI, "refresh_session", AsyncMock(return_value=True))
        return EeroClient(session=mock_session)

    @pytest.mark.asyncio
    async def test_session_refresh_signal_refreshes_replays_and_caches(self, client, mock_session):
        """A 401 error.session.refresh on /account refreshes once, replays, and caches."""
        envelope = api_success_response({"networks": {"data": []}})
        mock_session.request.side_effect = [
            create_mock_response(401, self.SESSION_REFRESH_BODY),
            create_mock_response(200, envelope),
        ]

        assert await client.get_account() == envelope

        AuthAPI.refresh_session.assert_awaited_once()
        assert mock_session.request.call_count == 2
        replay = mock_session.request.call_args_list[1]
        assert replay.args[1].endswith("/account")
        assert replay.kwargs["headers"]["X-User-Token"] == "new_token"
        assert await client.get_account() == envelope
        assert mock_session.request.call_count == 2

    @pytest.mark.asyncio
    async def test_no_session_raises_before_any_request(self, client, mock_session, monkeypatch):
        """Without a session no unauthenticated request is sent and nothing is cached."""
        monkeypatch.setattr(AuthAPI, "get_auth_token", AsyncMock(return_value=None))

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await client.get_account()

        mock_session.request.assert_not_called()
        assert client._get_from_cache("account") is None


class TestEeroClientNetworkDiscoveryFallback:
    """Tests for the /account fallback taken when /networks comes back empty."""

    EMPTY_NETWORKS = {"meta": {"code": 200}, "data": {"networks": []}}

    @pytest.fixture
    def client(self, mock_session):
        """A client whose /networks read is empty and has no preferred network."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None
        client._api.networks.get_networks = AsyncMock(return_value=self.EMPTY_NETWORKS)
        return client

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "error",
        [
            EeroAuthenticationException("Not authenticated"),
            EeroRateLimitException("Rate limited"),
            EeroTimeoutException("Timed out"),
            EeroNetworkException("Connection reset"),
            EeroAPIException(500, "Server error"),
        ],
        ids=lambda error: type(error).__name__,
    )
    async def test_fallback_failure_propagates_and_caches_nothing(self, client, error):
        """A failed fallback is not an empty account: it propagates and fills no cache."""
        client._api.account.get_account = AsyncMock(side_effect=error)

        with pytest.raises(type(error)) as raised:
            await client.get_networks()

        assert raised.value is error
        assert client._get_from_cache("networks") is None
        assert client._get_from_cache("account") is None
        assert client.preferred_network_id is None

    @pytest.mark.asyncio
    async def test_recovers_after_fallback_failure(self, client):
        """A later call re-reads and auto-selects once the account read succeeds."""
        account = api_success_response({"networks": {"data": [{"url": "/2.2/networks/77"}]}})
        client._api.account.get_account = AsyncMock(
            side_effect=[EeroRateLimitException("Rate limited"), account]
        )

        with pytest.raises(EeroRateLimitException):
            await client.get_networks()
        result = await client.get_networks()

        assert result["data"] == {"networks": [{"url": "/2.2/networks/77"}]}
        assert client.preferred_network_id == "77"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "account",
        [
            {"meta": {"code": 200}, "data": {"networks": {"data": []}}},
            {"meta": {"code": 200}, "data": {"networks": []}},
            {"meta": {"code": 200}, "data": {}},
            {"meta": {"code": 200}, "data": None},
            {"meta": {"code": 200}, "data": {"networks": "unexpected"}},
            [],
        ],
        ids=["wrapped", "bare", "no-networks", "null-data", "bad-networks", "non-object"],
    )
    async def test_empty_account_result_is_cached(self, client, account):
        """A successful fallback that finds no networks is a cacheable empty result."""
        client._api.account.get_account = AsyncMock(return_value=account)

        assert await client.get_networks() == self.EMPTY_NETWORKS
        assert client._get_from_cache("networks") == self.EMPTY_NETWORKS
        assert client.preferred_network_id is None
        assert await client.get_networks() == self.EMPTY_NETWORKS
        client._api.networks.get_networks.assert_awaited_once()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("wrapped", [True, False], ids=["wrapped", "bare"])
    async def test_account_networks_replace_empty_result(self, client, wrapped):
        """Networks found on /account are returned, cached, and auto-selected."""
        networks = [{"url": "/2.2/networks/77"}]
        listing = {"data": networks} if wrapped else networks
        client._api.account.get_account = AsyncMock(
            return_value=api_success_response({"networks": listing})
        )

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": {"networks": networks}}
        assert client._get_from_cache("networks") == result
        assert client.preferred_network_id == "77"


class TestEeroClientAdminNetworkMerge:
    """Tests for adding admin-only networks from /account when /networks is not empty (#199)."""

    OWNED = {"url": "/2.2/networks/111", "name": "lakehouse"}
    ADMIN = {"url": "/2.2/networks/222", "name": "Bosch", "access_expires_on": None}

    @pytest.fixture
    def client(self, mock_session):
        """A client with no preferred network whose /networks lists only the owned network."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"networks": [self.OWNED]}}
        )
        return client

    @staticmethod
    def account_with(*networks):
        return api_success_response({"networks": {"data": list(networks)}})

    @pytest.mark.asyncio
    async def test_admin_network_is_appended_after_owned(self, client):
        """A network listed only on /account is added after the owned networks."""
        client._api.account.get_account = AsyncMock(
            return_value=self.account_with(self.ADMIN, self.OWNED)
        )

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": {"networks": [self.OWNED, self.ADMIN]}}
        assert client._get_from_cache("networks") == result
        # The owned network stays first, so auto-selection is unchanged.
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "duplicate",
        [
            {"url": "/2.2/networks/111"},
            {"url": "/2.2/networks/111/"},
            {"id": 111},
            {"id": "111", "url": "/2.2/networks/111"},
        ],
        ids=["url", "trailing-slash", "int-id", "str-id"],
    )
    async def test_owned_networks_are_not_duplicated(self, client, duplicate):
        """A network on both endpoints is listed once, however its identity is spelled."""
        client._api.account.get_account = AsyncMock(
            return_value=self.account_with(duplicate, self.ADMIN)
        )

        result = await client.get_networks()

        assert result["data"]["networks"] == [self.OWNED, self.ADMIN]

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing, expected",
        [
            ([OWNED], [OWNED, ADMIN]),
            ({"data": [OWNED]}, {"data": [OWNED, ADMIN]}),
            ({"networks": [OWNED], "count": 1}, {"networks": [OWNED, ADMIN], "count": 1}),
        ],
        ids=["bare-list", "data-key", "networks-key"],
    )
    async def test_response_shape_is_preserved(self, client, listing, expected):
        """Admin networks go into whichever list shape /networks returned."""
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": listing}
        )
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.ADMIN))

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": expected}

    @pytest.mark.asyncio
    async def test_nothing_extra_returns_networks_response(self, client):
        """With no admin-only networks, the /networks response comes back as it was."""
        original = client._api.networks.get_networks.return_value
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.OWNED))

        assert await client.get_networks() is original

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "error",
        [
            EeroAuthenticationException("Not authenticated"),
            EeroRateLimitException("Rate limited"),
            EeroTimeoutException("Timed out"),
            EeroNetworkException("Connection reset"),
            EeroAPIException(500, "Server error"),
        ],
        ids=lambda error: type(error).__name__,
    )
    async def test_account_failure_keeps_owned_networks_uncached(self, client, error):
        """A failed /account read returns the owned networks without caching them."""
        original = client._api.networks.get_networks.return_value
        client._api.account.get_account = AsyncMock(side_effect=error)

        assert await client.get_networks() is original
        assert client.preferred_network_id == "111"
        assert not client._is_cache_valid("networks")

    @pytest.mark.asyncio
    @pytest.mark.parametrize("refresh", [False, True], ids=["first-read", "refresh"])
    async def test_account_failure_uncached_on_recently_booted_host(
        self, client, monkeypatch, refresh
    ):
        """The partial list stays uncached even when the monotonic clock is near 0.

        time.monotonic() tracks host uptime, so on a freshly booted CI runner it
        can be below the cache timeout; an entry stamped 0 would then look fresh.
        """
        monkeypatch.setattr(eero_client_module, "time", SimpleNamespace(monotonic=lambda: 5.0))
        if refresh:
            client._api.account.get_account = AsyncMock(return_value=self.account_with(self.OWNED))
            await client.get_networks()
            assert client._is_cache_valid("networks")
            client._cache.pop("account", None)
        client._api.account.get_account = AsyncMock(side_effect=EeroTimeoutException("Timed out"))

        await client.get_networks(refresh_cache=refresh)

        assert not client._is_cache_valid("networks")
        assert client._get_from_cache("networks") is None

    @pytest.mark.asyncio
    async def test_next_call_retries_after_account_failure(self, client):
        """Because the partial list is not cached, the next call picks up admin networks."""
        client._api.account.get_account = AsyncMock(
            side_effect=[EeroTimeoutException("Timed out"), self.account_with(self.ADMIN)]
        )

        first = await client.get_networks()
        second = await client.get_networks()

        assert first["data"]["networks"] == [self.OWNED]
        assert second["data"]["networks"] == [self.OWNED, self.ADMIN]
        assert client._api.networks.get_networks.await_count == 2
        assert client._get_from_cache("networks") == second

    @pytest.mark.asyncio
    async def test_fresh_cached_account_is_reused(self, client):
        """A fresh cached /account response is reused, even when refreshing networks."""
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.ADMIN))
        await client.get_account()

        result = await client.get_networks()
        refreshed = await client.get_networks(refresh_cache=True)

        client._api.account.get_account.assert_awaited_once()
        assert client._api.networks.get_networks.await_count == 2
        assert (
            result["data"]["networks"]
            == refreshed["data"]["networks"]
            == [
                self.OWNED,
                self.ADMIN,
            ]
        )

    @pytest.mark.asyncio
    async def test_stale_account_cache_is_refetched(self, client):
        """Once the cached /account response has expired, it is fetched again."""
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.ADMIN))
        await client.get_account()
        client._cache["account"]["timestamp"] = time.monotonic() - client._cache_timeout - 1

        await client.get_networks()

        assert client._api.account.get_account.await_count == 2

    @pytest.mark.asyncio
    async def test_nested_networks_container_is_preserved(self, client):
        """The nested {"count", "data"} container keeps its shape; count follows the merged list."""
        # Setting the preferred network first is the former workaround for this shape (#209).
        client.set_preferred_network("111")
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"networks": {"count": 1, "data": [self.OWNED]}},
            }
        )
        client._api.account.get_account = AsyncMock(
            return_value=self.account_with(self.OWNED, self.ADMIN)
        )

        result = await client.get_networks()

        assert result == {
            "meta": {"code": 200},
            "data": {"networks": {"count": 2, "data": [self.OWNED, self.ADMIN]}},
        }
        assert result["data"]["networks"]["count"] == len(result["data"]["networks"]["data"])
        assert client._get_from_cache("networks") == result

    @pytest.mark.asyncio
    async def test_nested_networks_container_without_extras_is_unchanged(self, client):
        """With no admin-only networks, a nested container comes back exactly as it was."""
        client.set_preferred_network("111")
        original = {
            "meta": {"code": 200},
            "data": {"networks": {"count": 1, "data": [self.OWNED]}},
        }
        client._api.networks.get_networks = AsyncMock(return_value=original)
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.OWNED))

        assert await client.get_networks() is original

    @pytest.mark.asyncio
    async def test_nested_container_merges_without_preferred_network(self, client):
        """The nested container is merged and auto-selected with no set_preferred_network workaround."""
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"networks": {"count": 1, "data": [self.OWNED]}},
            }
        )
        client._api.account.get_account = AsyncMock(
            return_value=self.account_with(self.OWNED, self.ADMIN)
        )

        result = await client.get_networks()

        assert result["data"]["networks"] == {"count": 2, "data": [self.OWNED, self.ADMIN]}
        assert client._get_from_cache("networks") == result
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    async def test_nested_container_without_extras_is_unchanged_without_preferred_network(
        self, client
    ):
        """An unmerged nested container is returned as-is and still auto-selects a network."""
        original = {
            "meta": {"code": 200},
            "data": {"networks": {"count": 1, "data": [self.OWNED]}},
        }
        client._api.networks.get_networks = AsyncMock(return_value=original)
        client._api.account.get_account = AsyncMock(return_value=self.account_with(self.OWNED))

        assert await client.get_networks() is original
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    async def test_refresh_failure_drops_superseded_cache_entry(self, client):
        """A refresh that cannot read /account drops the older cached list, so the next call retries."""
        client._api.account.get_account = AsyncMock(
            side_effect=[
                self.account_with(self.OWNED),
                EeroTimeoutException("Timed out"),
                self.account_with(self.OWNED, self.ADMIN),
            ]
        )
        first = await client.get_networks()
        assert client._is_cache_valid("networks")
        # Expire the cached /account response so the refresh has to read it again.
        client._cache["account"]["timestamp"] = time.monotonic() - client._cache_timeout - 1

        refreshed = await client.get_networks(refresh_cache=True)
        assert not client._is_cache_valid("networks")
        retried = await client.get_networks()

        assert first["data"]["networks"] == refreshed["data"]["networks"] == [self.OWNED]
        assert retried["data"]["networks"] == [self.OWNED, self.ADMIN]
        assert client._api.account.get_account.await_count == 3
        assert client._get_from_cache("networks") == retried

    @pytest.mark.asyncio
    async def test_refresh_failure_keeps_newer_concurrent_entry(self, client):
        """A failed /account read does not drop a networks entry another call stored meanwhile."""
        newer = {"meta": {"code": 200}, "data": {"networks": [self.OWNED, self.ADMIN]}}

        async def store_newer_then_fail():
            client._update_cache("networks", None, newer)
            raise EeroTimeoutException("Timed out")

        client._api.account.get_account = AsyncMock(side_effect=store_newer_then_fail)

        await client.get_networks(refresh_cache=True)

        assert client._is_cache_valid("networks")
        assert client._get_from_cache("networks") == newer


# ========================== Nested /networks container (#209, #210) ==========================

NET_A = {"url": "/2.2/networks/111", "name": "lakehouse"}
NET_B = {"url": "/2.2/networks/222", "name": "Bosch"}


def _nested(*networks, **extra):
    """A nested ``{"count": N, "data": [...]}`` networks container."""
    return {"count": len(networks), "data": list(networks), **extra}


def _networks_response(listing: Any) -> Dict[str, Any]:
    return {"meta": {"code": 200}, "data": {"networks": listing}}


def _account_with(*networks):
    return api_success_response({"networks": {"data": list(networks)}})


class TestNetworksListHelper:
    """EeroClient._networks_listing / _listing_items / _listing_is_empty (#209)."""

    NESTED = _nested(NET_A, NET_B)

    @pytest.mark.parametrize(
        "response, expected",
        [
            ({"data": [NET_A, NET_B]}, (None, [NET_A, NET_B])),
            ({"data": {"networks": [NET_A, NET_B]}}, ("networks", [NET_A, NET_B])),
            ({"data": {"data": [NET_A, NET_B]}}, ("data", [NET_A, NET_B])),
            ({"data": {"networks": _nested(NET_A, NET_B)}}, ("networks", _nested(NET_A, NET_B))),
            ({"data": {"data": _nested(NET_A, NET_B)}}, ("data", _nested(NET_A, NET_B))),
            (
                {"meta": {"code": 200}, "data": {"networks": _nested(NET_A, extra="x")}},
                ("networks", _nested(NET_A, extra="x")),
            ),
            # First truthy key wins, falsy values are skipped (as on master).
            ({"data": {"networks": [NET_A], "data": [NET_B]}}, ("networks", [NET_A])),
            ({"data": {"networks": [], "data": [NET_B]}}, ("data", [NET_B])),
            ({"data": {"networks": {}, "data": [NET_B]}}, ("data", [NET_B])),
            ({"data": {"networks": None, "data": [NET_B]}}, ("data", [NET_B])),
            ({"data": {"networks": "", "data": [NET_B]}}, ("data", [NET_B])),
            # A truthy but empty container is still "truthy": it is chosen.
            (
                {"data": {"networks": {"count": 0, "data": []}, "data": [NET_B]}},
                ("networks", {"count": 0, "data": []}),
            ),
            # Malformed but truthy values are chosen as found.
            ({"data": {"networks": "text"}}, ("networks", "text")),
            ({"data": {"networks": 5, "data": [NET_B]}}, ("networks", 5)),
            ({"data": {"networks": {"count": 1}}}, ("networks", {"count": 1})),
        ],
        ids=[
            "data-list",
            "networks-list",
            "data-data-list",
            "nested-networks",
            "nested-data",
            "nested-extras",
            "networks-wins",
            "empty-list-skipped",
            "empty-dict-skipped",
            "none-skipped",
            "empty-str-skipped",
            "empty-container-is-truthy",
            "malformed-str",
            "malformed-int-wins",
            "malformed-count-only",
        ],
    )
    def test_listing_key_and_raw(self, response, expected):
        """The key/raw pair follows the first-truthy-key choice."""
        assert EeroClient._networks_listing(response) == expected

    @pytest.mark.parametrize(
        "response",
        [
            {"data": []},
            {"data": {"networks": []}},
            {"data": {"data": []}},
            {"data": {"networks": {}, "data": {}}},
            {"data": {"networks": None, "data": None}},
            {"data": {}},
            {"data": None},
            {"data": "text"},
            {"data": 5},
            {"data": True},
            {},
            {"meta": {"code": 200}},
            None,
            "text",
            42,
            [NET_A],
        ],
        ids=lambda value: repr(value)[:40],
    )
    def test_listing_absent_is_none_and_empty_list(self, response):
        """Absent or unusable listings give (None, []) and never raise."""
        assert EeroClient._networks_listing(response) == (None, [])

    @pytest.mark.parametrize(
        "raw",
        [
            [NET_A, NET_B],
            _nested(NET_A, NET_B),
            _nested(NET_A, NET_B, extra="x"),
            {"data": [NET_A, NET_B]},
        ],
        ids=["list", "nested", "nested-extras", "data-only"],
    )
    def test_listing_items_extracts_the_list(self, raw):
        """Lists and containers with a list `data` yield the networks, in order."""
        assert EeroClient._listing_items(raw) == [NET_A, NET_B]

    @pytest.mark.parametrize(
        "raw",
        [
            [],
            {},
            None,
            "",
            "text",
            5,
            True,
            {"count": 1},
            {"count": 1, "data": None},
            {"count": 1, "data": "text"},
            {"count": 1, "data": {"a": 1}},
            {"count": 0, "data": []},
        ],
        ids=lambda value: repr(value)[:40],
    )
    def test_listing_items_degrades_to_empty_list(self, raw):
        """Empty or malformed listings yield [] without raising."""
        assert EeroClient._listing_items(raw) == []

    @pytest.mark.parametrize(
        "raw",
        [[], {}, None, "", 0, False, {"count": 0, "data": []}, {"data": []}],
        ids=lambda value: repr(value)[:40],
    )
    def test_listing_is_empty_true(self, raw):
        """Falsy listings and containers with `data == []` are empty."""
        assert EeroClient._listing_is_empty(raw) is True

    @pytest.mark.parametrize(
        "raw",
        [
            [NET_A],
            _nested(NET_A),
            "text",
            5,
            True,
            {"count": 1},
            {"count": 1, "data": None},
            {"count": 1, "data": "text"},
            {"count": 1, "data": {}},
            {"count": 0, "data": ()},
        ],
        ids=lambda value: repr(value)[:40],
    )
    def test_listing_is_empty_false_for_non_empty_or_malformed(self, raw):
        """Real listings and malformed truthy values are not empty (no fallback)."""
        assert EeroClient._listing_is_empty(raw) is False


class TestEeroClientNestedNetworksContainer:
    """get_networks / auto-discovery with the nested container shape (#209, #210)."""

    @pytest.fixture
    def client(self, mock_session):
        """A client with no preferred network and an /account that has no extra networks."""
        client = EeroClient(session=mock_session)
        client._preferred_network_id = None
        client._api.account.get_account = AsyncMock(return_value=_account_with())
        return client

    @staticmethod
    def serve(client, listing):
        client._api.networks.get_networks = AsyncMock(return_value=_networks_response(listing))

    # ---- #209: default-network selection ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing, expected",
        [
            ([NET_A, NET_B], "111"),
            ([{"id": "abc", "url": "/2.2/networks/111"}, NET_B], "abc"),
            ([{"id": 12345678}], "12345678"),
            ([{"url": "/2.2/networks/333/"}], "333"),
            (_nested(NET_A, NET_B), "111"),
            (_nested({"id": "abc", "url": "/2.2/networks/111"}, NET_B), "abc"),
            (_nested({"id": 12345678}), "12345678"),
            (_nested({"url": "/2.2/networks/333/"}), "333"),
            ({"data": [NET_A, NET_B]}, "111"),
        ],
        ids=[
            "flat-url",
            "flat-id-wins",
            "flat-int-id",
            "flat-trailing-slash",
            "nested-url",
            "nested-id-wins",
            "nested-int-id",
            "nested-trailing-slash",
            "data-keyed",
        ],
    )
    async def test_default_network_is_the_first_network(self, client, listing, expected):
        """The preferred network comes from the first network, in every /networks shape."""
        self.serve(client, listing)

        await client.get_networks()

        assert client.preferred_network_id == expected
        assert isinstance(client.preferred_network_id, str)

    @pytest.mark.asyncio
    async def test_existing_preferred_network_is_not_overridden(self, client):
        """A preferred network that is already set wins over the first listed network."""
        client.set_preferred_network("999")
        self.serve(client, _nested(NET_A))

        await client.get_networks()

        assert client.preferred_network_id == "999"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing",
        [
            ["not-a-dict"],
            [None],
            [42],
            [["nested"]],
            _nested("not-a-dict"),
            _nested(None),
            _nested(["nested"]),
            [{"name": "no id or url"}],
            _nested({"name": "no id or url"}),
        ],
        ids=[
            "flat-str",
            "flat-none",
            "flat-int",
            "flat-list",
            "nested-str",
            "nested-none",
            "nested-list",
            "flat-no-identity",
            "nested-no-identity",
        ],
    )
    async def test_unusable_first_network_sets_no_preferred_network(self, client, listing):
        """A first element that is not a usable network dict neither crashes nor selects."""
        self.serve(client, listing)

        result = await client.get_networks()

        assert result["data"]["networks"] == listing
        assert client.preferred_network_id is None

    # ---- #209: auto-discovery ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing",
        [[NET_A, NET_B], _nested(NET_A, NET_B)],
        ids=["flat", "nested"],
    )
    async def test_method_without_network_id_auto_discovers(self, client, listing):
        """get_network() with no id resolves the first network for either shape."""
        self.serve(client, listing)
        client._api.networks.get_network = AsyncMock(return_value=api_success_response({}))

        await client.get_network()

        client._api.networks.get_network.assert_awaited_once_with("111")
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("listing", [[], {"count": 0, "data": []}], ids=["flat", "nested"])
    async def test_auto_discovery_without_networks_raises_as_before(self, client, listing):
        """With no networks anywhere, the missing-network error is unchanged."""
        self.serve(client, listing)
        client._api.networks.get_network = AsyncMock()

        with pytest.raises(EeroException, match="No network ID provided"):
            await client.get_network()

        client._api.networks.get_network.assert_not_awaited()

    @pytest.mark.asyncio
    @pytest.mark.parametrize("listing", [["junk"], _nested(None)], ids=["flat", "nested"])
    async def test_auto_discovery_with_unusable_first_network_raises(self, client, listing):
        """A non-dict first network ends in the missing-network error.

        Master raised AttributeError for a non-dict first element of a flat list and
        KeyError for the nested container; both now end in the same EeroException.
        """
        self.serve(client, listing)

        with pytest.raises(EeroException, match="No network ID provided"):
            await client._ensure_network_id(None)

    # ---- #209: empty container takes the /account fallback ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing", [[], {"count": 0, "data": []}], ids=["flat-empty", "nested-empty"]
    )
    async def test_empty_listing_reads_account_with_refresh(self, client, listing):
        """An empty /networks listing, flat or nested, falls back to a refreshed /account read."""
        self.serve(client, listing)
        client._api.account.get_account = AsyncMock(return_value=_account_with())
        # A fresh cached account must not be reused for the fallback.
        await client.get_account()
        client._api.account.get_account.reset_mock()

        await client.get_networks()

        client._api.account.get_account.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_empty_container_fallback_keeps_nested_shape(self, client):
        """Networks from /account fill the nested container; count matches, other keys stay."""
        self.serve(client, {"count": 0, "data": [], "next": "cursor"})
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result == {
            "meta": {"code": 200},
            "data": {"networks": {"count": 2, "data": [NET_A, NET_B], "next": "cursor"}},
        }
        assert client._get_from_cache("networks") == result
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "container, expected",
        [
            ({"data": []}, {"data": [NET_A, NET_B]}),
            ({"data": [], "next": "c"}, {"data": [NET_A, NET_B], "next": "c"}),
        ],
        ids=["no-count", "no-count-extra-key"],
    )
    async def test_empty_container_fallback_adds_no_count_key(self, client, container, expected):
        """The fallback sets count only if the empty container already had one."""
        self.serve(client, container)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": {"networks": expected}}
        assert "count" not in result["data"]["networks"]

    @pytest.mark.asyncio
    async def test_empty_flat_fallback_keeps_flat_shape(self, client):
        """The flat empty list still comes back as a flat list (regression guard)."""
        self.serve(client, [])
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A))

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": {"networks": [NET_A]}}
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing", [[], {"count": 0, "data": []}], ids=["flat-empty", "nested-empty"]
    )
    @pytest.mark.parametrize(
        "error",
        [
            EeroAuthenticationException("Not authenticated"),
            EeroRateLimitException("Rate limited"),
            EeroAPIException(500, "Server error"),
        ],
        ids=lambda error: type(error).__name__,
    )
    async def test_fallback_failure_propagates_and_caches_nothing(self, client, listing, error):
        """A failed /account fallback is not an empty account, whichever shape /networks used."""
        self.serve(client, listing)
        client._api.account.get_account = AsyncMock(side_effect=error)

        with pytest.raises(type(error)) as raised:
            await client.get_networks()

        assert raised.value is error
        assert client._get_from_cache("networks") is None
        assert client._get_from_cache("account") is None
        assert client.preferred_network_id is None

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing", [[], {"count": 0, "data": []}], ids=["flat-empty", "nested-empty"]
    )
    async def test_account_without_networks_caches_the_empty_result(self, client, listing):
        """/account with no networks yields a cached empty result, like the flat case."""
        self.serve(client, listing)
        client._api.account.get_account = AsyncMock(return_value=_account_with())

        first = await client.get_networks()
        second = await client.get_networks()

        assert first == _networks_response(listing)
        assert client._get_from_cache("networks") == first
        assert second == first
        assert client.preferred_network_id is None
        client._api.networks.get_networks.assert_awaited_once()

    # ---- reviewer findings: one listing key throughout, malformed values untouched ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "malformed",
        ["text", 5, True, {"count": 1}, {"count": 1, "data": None}],
        ids=["str", "int", "bool", "count-only", "count-data-none"],
    )
    @pytest.mark.parametrize("account_fails", [False, True], ids=["account-ok", "account-fails"])
    async def test_malformed_networks_value_is_returned_unchanged(
        self, client, malformed, account_fails
    ):
        """F1: a malformed truthy data.networks is not "empty": no /account call, cached as is."""
        client.set_preferred_network("999")
        client._api.account.get_account = AsyncMock(
            side_effect=EeroAPIException(500, "boom") if account_fails else None,
            return_value=_account_with(NET_B),
        )
        response = _networks_response(malformed)
        client._api.networks.get_networks = AsyncMock(return_value=response)

        result = await client.get_networks()

        assert result == response
        assert client._get_from_cache("networks") == response
        assert client._api.account.get_account.await_count == 0

    @pytest.mark.asyncio
    async def test_empty_dict_networks_falls_back_to_flat_listing(self, client):
        """F2: data.networks == {} falls back and yields the flat {"networks": [B]}."""
        client._api.networks.get_networks = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {"networks": {}}}
        )
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_B))

        result = await client.get_networks()

        assert result == {"meta": {"code": 200}, "data": {"networks": [NET_B]}}
        assert client.preferred_network_id == "222"

    @pytest.mark.asyncio
    async def test_empty_networks_container_beats_data_list(self, client):
        """F3: networks (empty container) is the listing, so /account fills it; data is not mixed in."""
        owned = {"url": "/2.2/networks/111", "name": "owned"}
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"networks": {"count": 0, "data": []}, "data": [owned]},
            }
        )
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_B))

        result = await client.get_networks()

        client._api.account.get_account.assert_awaited_once()
        assert result == {
            "meta": {"code": 200},
            "data": {"networks": {"count": 1, "data": [NET_B]}},
        }
        # The admin network is not placed before/after a listing it did not come from.
        assert client.preferred_network_id == "222"

    @pytest.mark.asyncio
    async def test_empty_data_data_container_keeps_its_key(self, client):
        """F4: an empty container under data.data is refilled under data.data, not flattened."""
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"data": {"count": 0, "data": []}},
            }
        )
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result == {
            "meta": {"code": 200},
            "data": {"data": {"count": 2, "data": [NET_A, NET_B]}},
        }
        assert "networks" not in result["data"]
        assert client.preferred_network_id == "111"

    @pytest.mark.asyncio
    async def test_merge_writes_back_under_the_source_key(self, client):
        """Admin networks merge into a container under data.data, leaving other keys alone."""
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"data": {"count": 1, "data": [NET_A]}, "other": "kept"},
            }
        )
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result == {
            "meta": {"code": 200},
            "data": {"data": {"count": 2, "data": [NET_A, NET_B]}, "other": "kept"},
        }
        assert "networks" not in result["data"]
        assert client._get_from_cache("networks") == result

    @pytest.mark.asyncio
    async def test_merge_into_networks_key_when_data_key_also_present(self, client):
        """With both keys truthy, the merge writes to data.networks (the chosen key)."""
        client._api.networks.get_networks = AsyncMock(
            return_value={
                "meta": {"code": 200},
                "data": {"networks": [NET_A], "data": ["sentinel"]},
            }
        )
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result["data"] == {"networks": [NET_A, NET_B], "data": ["sentinel"]}

    @pytest.mark.asyncio
    @pytest.mark.parametrize("response", [None, "str"], ids=["none", "str"])
    async def test_non_dict_response_raises_attribute_error_without_account(self, client, response):
        """A non-dict /networks response raises AttributeError as on master; /account untouched."""
        client._api.networks.get_networks = AsyncMock(return_value=response)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_B))

        with pytest.raises(AttributeError):
            await client.get_networks()

        assert client._api.account.get_account.await_count == 0

    # ---- #210: count follows the merged list ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "container, expected",
        [
            ({"count": 1, "data": [NET_A]}, {"count": 2, "data": [NET_A, NET_B]}),
            ({"count": 99, "data": [NET_A]}, {"count": 2, "data": [NET_A, NET_B]}),
            (
                {"count": 1, "data": [NET_A], "next": "c", "meta": {"k": 1}},
                {"count": 2, "data": [NET_A, NET_B], "next": "c", "meta": {"k": 1}},
            ),
            ({"data": [NET_A]}, {"data": [NET_A, NET_B]}),
            ({"data": [NET_A], "next": "c"}, {"data": [NET_A, NET_B], "next": "c"}),
        ],
        ids=["count", "stale-count", "other-keys", "no-count", "no-count-other-keys"],
    )
    async def test_count_is_recomputed_only_when_present(self, client, container, expected):
        """count tracks the merged length; it is never added to a container that lacked it."""
        self.serve(client, container)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result["data"]["networks"] == expected
        assert ("count" in result["data"]["networks"]) == ("count" in container)

    @pytest.mark.asyncio
    async def test_count_covers_every_appended_network(self, client):
        """Several admin networks all land in the list and in count."""
        extras = [{"url": f"/2.2/networks/{n}"} for n in (222, 333, 444)]
        self.serve(client, _nested(NET_A))
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, *extras))

        result = await client.get_networks()

        assert result["data"]["networks"]["data"] == [NET_A, *extras]
        assert result["data"]["networks"]["count"] == 4

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "container",
        [
            {"count": 1, "data": [NET_A]},
            {"count": 5, "data": [NET_A], "next": "c"},
            {"data": [NET_A]},
        ],
        ids=["count", "stale-count", "no-count"],
    )
    async def test_container_is_untouched_when_nothing_is_appended(self, client, container):
        """With nothing to append the response is the same object, count included."""
        original = _networks_response(container)
        snapshot = {"meta": {"code": 200}, "data": {"networks": dict(container)}}
        client._api.networks.get_networks = AsyncMock(return_value=original)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A))

        result = await client.get_networks()

        assert result is original
        assert result == snapshot

    @pytest.mark.asyncio
    async def test_merge_does_not_mutate_the_networks_response(self, client):
        """Merging builds a new container; the response /networks returned is left alone."""
        container = {"count": 1, "data": [NET_A]}
        original = _networks_response(container)
        client._api.networks.get_networks = AsyncMock(return_value=original)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A, NET_B))

        result = await client.get_networks()

        assert result is not original
        assert original == _networks_response({"count": 1, "data": [NET_A]})

    # ---- caching is unchanged ----

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing",
        [[NET_A], _nested(NET_A)],
        ids=["flat", "nested"],
    )
    async def test_response_is_cached_and_reused(self, client, listing):
        """Flat and nested responses are cached the same way and served from the cache."""
        self.serve(client, listing)

        first = await client.get_networks()
        second = await client.get_networks()

        assert second == first
        assert client._get_from_cache("networks") == first
        client._api.networks.get_networks.assert_awaited_once()

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "listing",
        [[NET_A], _nested(NET_A)],
        ids=["flat", "nested"],
    )
    async def test_account_failure_drops_superseded_entry_for_either_shape(
        self, client, monkeypatch, listing
    ):
        """A refresh that cannot read /account drops the older cache entry, for both shapes."""
        clock = SimpleNamespace(now=100.0)
        monkeypatch.setattr(
            eero_client_module, "time", SimpleNamespace(monotonic=lambda: clock.now)
        )
        self.serve(client, listing)
        client._api.account.get_account = AsyncMock(return_value=_account_with(NET_A))
        await client.get_networks()
        assert client._is_cache_valid("networks")
        # Expire the cached /account response so the refresh has to read it again.
        clock.now += client._cache_timeout + 1
        client._api.account.get_account = AsyncMock(side_effect=EeroTimeoutException("Timed out"))

        refreshed = await client.get_networks(refresh_cache=True)

        assert refreshed["data"]["networks"] == listing
        assert not client._is_cache_valid("networks")


class TestEeroAndDeviceCacheNetworkSpellings:
    """Eero and device caches share one key across bare id, path, and URL network spellings."""

    NETWORK_SPELLINGS = (
        "n1",
        "/2.2/networks/n1",
        "https://api-user.e2ro.com/2.2/networks/n1",
    )

    @pytest.fixture
    def client(self):
        client = EeroClient(MagicMock())
        client._preferred_network_id = "n1"
        client._api.eeros.get_eeros = AsyncMock(
            side_effect=[
                {
                    "meta": {"code": 200},
                    "data": [{"url": "/2.2/eeros/e1", "serial": "s1", "led_on": True}],
                },
                {
                    "meta": {"code": 200},
                    "data": [{"url": "/2.2/eeros/e1", "serial": "s1", "led_on": False}],
                },
            ]
        )
        client._api.eeros.reboot_eero = AsyncMock(return_value={"meta": {"code": 200}, "data": {}})
        client._api.devices.get_devices = AsyncMock(
            side_effect=[
                {
                    "meta": {"code": 200},
                    "data": [{"url": "/2.2/networks/n1/devices/d1", "paused": False}],
                },
                {
                    "meta": {"code": 200},
                    "data": [{"url": "/2.2/networks/n1/devices/d1", "paused": True}],
                },
            ]
        )
        client._api.devices.get_device = AsyncMock(
            side_effect=[
                {
                    "meta": {"code": 200},
                    "data": {"url": "/2.2/networks/n1/devices/d1", "paused": False},
                },
                {
                    "meta": {"code": 200},
                    "data": {"url": "/2.2/networks/n1/devices/d1", "paused": True},
                },
            ]
        )
        client._api.devices.pause_device = AsyncMock(
            return_value={"meta": {"code": 200}, "data": {}}
        )
        return client

    @pytest.mark.parametrize("net_spelling", NETWORK_SPELLINGS)
    def test_device_cache_key_canonicalises_network_id(self, net_spelling):
        """Bare id, path, and URL forms of network_id produce the same device cache key."""
        assert EeroClient._device_cache_key(net_spelling, "aabbccddeeff") == "n1_aabbccddeeff"

    @pytest.mark.parametrize(
        "read_network", NETWORK_SPELLINGS, ids=["read-id", "read-path", "read-url"]
    )
    @pytest.mark.parametrize(
        "write_network", NETWORK_SPELLINGS, ids=["write-id", "write-path", "write-url"]
    )
    async def test_eeros_cache_invalidated_across_network_spellings(
        self, client, read_network, write_network
    ):
        """Reading eeros and writing with any network spelling must not serve stale data."""
        first = await client.get_eeros(network_id=read_network)
        assert first["data"][0]["led_on"] is True
        assert list(client._cache["eeros"]) == ["n1_eeros"]

        await client.reboot_eero("e1", network_id=write_network)
        assert client._cache["eeros"] == {}

        second = await client.get_eeros(network_id=read_network)
        assert second["data"][0]["led_on"] is False
        assert client._api.eeros.get_eeros.await_count == 2

    @pytest.mark.parametrize("lookup_network", NETWORK_SPELLINGS, ids=["id", "path", "url"])
    async def test_eero_parent_kwargs_hits_cache_across_network_spellings(
        self, client, lookup_network
    ):
        """Node-level parent lookup finds an eero cached under a different network spelling."""
        await client.get_eeros(network_id="/2.2/networks/n1")
        parent = client._eero_parent_kwargs(lookup_network, "e1")
        assert "parent" in parent
        assert parent["parent"]["serial"] == "s1"

    @pytest.mark.parametrize(
        "read_network", NETWORK_SPELLINGS, ids=["read-id", "read-path", "read-url"]
    )
    @pytest.mark.parametrize(
        "write_network", NETWORK_SPELLINGS, ids=["write-id", "write-path", "write-url"]
    )
    async def test_devices_list_cache_invalidated_across_network_spellings(
        self, client, read_network, write_network
    ):
        """Reading devices and writing with any network spelling must not serve stale data."""
        first = await client.get_devices(network_id=read_network)
        assert first["data"][0]["paused"] is False
        assert list(client._cache["devices"]) == ["n1_devices"]

        await client.pause_device("d1", True, network_id=write_network)
        assert client._cache["devices"] == {}

        second = await client.get_devices(network_id=read_network)
        assert second["data"][0]["paused"] is True
        assert client._api.devices.get_devices.await_count == 2

    @pytest.mark.parametrize(
        "read_network", NETWORK_SPELLINGS, ids=["read-id", "read-path", "read-url"]
    )
    @pytest.mark.parametrize(
        "write_network", NETWORK_SPELLINGS, ids=["write-id", "write-path", "write-url"]
    )
    async def test_single_device_cache_invalidated_across_network_spellings(
        self, client, read_network, write_network
    ):
        """Single-device cache entries share one key across network spellings."""
        first = await client.get_device("d1", network_id=read_network)
        assert first["data"]["paused"] is False
        assert list(client._cache["devices"]) == ["n1_d1"]

        await client.pause_device("d1", True, network_id=write_network)
        assert client._cache["devices"] == {}

        second = await client.get_device("d1", network_id=read_network)
        assert second["data"]["paused"] is True
        assert client._api.devices.get_device.await_count == 2
