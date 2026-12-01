"""Tests for DnsPoliciesAPI module."""

import logging
from types import MappingProxyType
from unittest.mock import AsyncMock, MagicMock

import pytest

from eero.api.dns_policies import PROFILE_CONTENT_FILTER_FLAGS, DnsPoliciesAPI
from eero.exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroPremiumRequiredException,
    EeroValidationException,
)

from .conftest import api_success_response, create_mock_response


class TestDnsPoliciesAPIInit:
    """Tests for DnsPoliciesAPI initialization."""

    def test_init_with_auth_api(self, mock_session):
        """Test initialization with AuthAPI."""
        auth_api = MagicMock()
        auth_api.session = mock_session
        api = DnsPoliciesAPI(auth_api)
        assert api._auth_api is auth_api


@pytest.fixture
def dns_policies_api(mock_session):
    """Create a DnsPoliciesAPI with mocked auth."""
    auth_api = MagicMock()
    auth_api.session = mock_session
    auth_api.get_auth_token = AsyncMock(return_value="auth_token")
    return DnsPoliciesAPI(auth_api)


class TestGetAdvancedContentFilter:
    """Tests for get_advanced_content_filter."""

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        data = {"allowed_list": [{"domain": "example.test"}], "blocked_list": []}
        envelope = api_success_response(data)
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.get_advanced_content_filter("network_123")

        assert result == envelope

    @pytest.mark.asyncio
    async def test_uses_literal_path_by_default(self, dns_policies_api, mock_session):
        """Test the default template is used with no parent."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.get_advanced_content_filter("network_123")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "GET"
        assert call_args.args[1].endswith(
            "/networks/network_123/dns_policies/advanced_content_filter"
        )

    @pytest.mark.asyncio
    async def test_prefers_parent_link(self, dns_policies_api, mock_session):
        """Test a published parent link is preferred over the template."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))
        parent = {
            "resources": {
                "advanced_content_filter": "/2.3/networks/network_123/dns_policies/advanced_content_filter"
            }
        }

        await dns_policies_api.get_advanced_content_filter("network_123", parent=parent)

        call_args = mock_session.request.call_args
        assert call_args.args[1].endswith(
            "/2.3/networks/network_123/dns_policies/advanced_content_filter"
        )

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api):
        """Test raises when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.get_advanced_content_filter("network_123")


class TestAllowDomain:
    """Tests for allow_domain."""

    @pytest.mark.asyncio
    async def test_only_domain_sent_by_default(self, dns_policies_api, mock_session):
        """Test only the required 'domain' key is sent with no optionals."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_domain("network_123", "example.test")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.kwargs["json"] == {"domain": "example.test"}
        assert call_args.args[1].endswith("/networks/network_123/dns_policies/network/allowed")

    @pytest.mark.parametrize(
        "kwargs,expected_extra",
        [
            ({"add_cname": True}, {"add_cname": True}),
            ({"reason_to_allow": 3}, {"reason_to_allow": 3}),
            ({"is_delete": True}, {"is_delete": True}),
            ({"keep_profiles": ["p_1"]}, {"keep_profiles": ["p_1"]}),
            (
                {"add_cname": False, "is_delete": False},
                {"add_cname": False, "is_delete": False},
            ),
        ],
    )
    @pytest.mark.asyncio
    async def test_only_given_optional_keys_sent(
        self, dns_policies_api, mock_session, kwargs, expected_extra
    ):
        """Test only explicitly supplied optional fields appear in the body."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_domain("network_123", "example.test", **kwargs)

        call_args = mock_session.request.call_args
        expected = {"domain": "example.test", **expected_extra}
        assert call_args.kwargs["json"] == expected

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write(self, dns_policies_api, mock_session, caplog):
        """Test the write logs the unconfirmed-write warning exactly once."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.allow_domain("network_123", "example.test")

        matches = [m for m in caplog.messages if "allow domain for network" in m]
        assert len(matches) == 1

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api):
        """Test raises when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.allow_domain("network_123", "example.test")


class TestAllowCnames:
    """Tests for allow_cnames."""

    @pytest.mark.asyncio
    async def test_sends_only_domains_field(self, dns_policies_api, mock_session):
        """Test the request body declares only 'domains'."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_cnames("network_123", ["cname.example.test"])

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.kwargs["json"] == {"domains": ["cname.example.test"]}
        assert call_args.args[1].endswith(
            "/networks/network_123/dns_policies/network/allowed/cnames"
        )

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write(self, dns_policies_api, mock_session, caplog):
        """Test the write logs the unconfirmed-write warning."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.allow_cnames("network_123", ["cname.example.test"])

        assert any("allow CNAMEs for network" in m for m in caplog.messages)


class TestBlockDomain:
    """Tests for block_domain."""

    @pytest.mark.asyncio
    async def test_only_domain_sent_by_default(self, dns_policies_api, mock_session):
        """Test only 'domain' is sent with no optionals."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.block_domain("network_123", "blocked.example.test")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.kwargs["json"] == {"domain": "blocked.example.test"}
        assert call_args.args[1].endswith("/networks/network_123/dns_policies/network/blocked")

    @pytest.mark.parametrize(
        "kwargs,expected_extra",
        [
            ({"is_delete": True}, {"is_delete": True}),
            ({"keep_profiles": ["p_1", "p_2"]}, {"keep_profiles": ["p_1", "p_2"]}),
        ],
    )
    @pytest.mark.asyncio
    async def test_only_given_optional_keys_sent(
        self, dns_policies_api, mock_session, kwargs, expected_extra
    ):
        """Test only explicitly supplied optional fields appear in the body."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.block_domain("network_123", "blocked.example.test", **kwargs)

        call_args = mock_session.request.call_args
        expected = {"domain": "blocked.example.test", **expected_extra}
        assert call_args.kwargs["json"] == expected


class TestAllowDomainForProfiles:
    """Tests for allow_domain_for_profiles."""

    @pytest.mark.asyncio
    async def test_domain_and_profiles_always_sent(self, dns_policies_api, mock_session):
        """Test the required fields are sent with no optionals."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_domain_for_profiles(
            "network_123", "example.test", profiles=["p_1"]
        )

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.kwargs["json"] == {"domain": "example.test", "profiles": ["p_1"]}
        assert call_args.args[1].endswith("/networks/network_123/dns_policies/profiles/allowed")

    @pytest.mark.parametrize(
        "kwargs,expected_extra",
        [
            ({"override": True}, {"override": True}),
            ({"add_cname": True}, {"add_cname": True}),
            ({"reason_to_allow": 1}, {"reason_to_allow": 1}),
            ({"is_delete": True}, {"is_delete": True}),
        ],
    )
    @pytest.mark.asyncio
    async def test_only_given_optional_keys_sent(
        self, dns_policies_api, mock_session, kwargs, expected_extra
    ):
        """Test only explicitly supplied optional fields appear in the body."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_domain_for_profiles(
            "network_123", "example.test", profiles=["p_1"], **kwargs
        )

        call_args = mock_session.request.call_args
        expected = {"domain": "example.test", "profiles": ["p_1"], **expected_extra}
        assert call_args.kwargs["json"] == expected


class TestAllowCnamesForProfiles:
    """Tests for allow_cnames_for_profiles."""

    @pytest.mark.asyncio
    async def test_sends_domains_and_profiles(self, dns_policies_api, mock_session):
        """Test the request body declares 'domains' and 'profiles'."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.allow_cnames_for_profiles(
            "network_123", ["cname.example.test"], profiles=["p_1"]
        )

        call_args = mock_session.request.call_args
        assert call_args.kwargs["json"] == {
            "domains": ["cname.example.test"],
            "profiles": ["p_1"],
        }
        assert call_args.args[1].endswith(
            "/networks/network_123/dns_policies/profiles/allowed/cnames"
        )


class TestBlockDomainForProfiles:
    """Tests for block_domain_for_profiles."""

    @pytest.mark.asyncio
    async def test_domain_and_profiles_always_sent(self, dns_policies_api, mock_session):
        """Test the required fields are sent with no optionals."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.block_domain_for_profiles(
            "network_123", "blocked.example.test", profiles=["p_1"]
        )

        call_args = mock_session.request.call_args
        assert call_args.kwargs["json"] == {
            "domain": "blocked.example.test",
            "profiles": ["p_1"],
        }
        assert call_args.args[1].endswith("/networks/network_123/dns_policies/profiles/blocked")

    @pytest.mark.parametrize(
        "kwargs,expected_extra",
        [
            ({"is_delete": True}, {"is_delete": True}),
            ({"override": True}, {"override": True}),
        ],
    )
    @pytest.mark.asyncio
    async def test_only_given_optional_keys_sent(
        self, dns_policies_api, mock_session, kwargs, expected_extra
    ):
        """Test only explicitly supplied optional fields appear in the body."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.block_domain_for_profiles(
            "network_123", "blocked.example.test", profiles=["p_1"], **kwargs
        )

        call_args = mock_session.request.call_args
        expected = {"domain": "blocked.example.test", "profiles": ["p_1"], **expected_extra}
        assert call_args.kwargs["json"] == expected


class TestGetProfileApplications:
    """Tests for get_profile_applications."""

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        data = {"applications": [], "categories_list": []}
        envelope = api_success_response(data)
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.get_profile_applications("network_123", "profile_1")

        assert result == envelope

    @pytest.mark.asyncio
    async def test_url(self, dns_policies_api, mock_session):
        """Test the literal path is used."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.get_profile_applications("network_123", "profile_1")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "GET"
        assert call_args.args[1].endswith(
            "/networks/network_123/dns_policies/profiles/profile_1/applications"
        )

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api):
        """Test raises when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.get_profile_applications("network_123", "profile_1")


class TestSetProfileBlockedApplications:
    """Tests for set_profile_blocked_applications."""

    @pytest.mark.asyncio
    async def test_sends_applications_field(self, dns_policies_api, mock_session):
        """Test the request body is {'applications': [...]}."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_profile_blocked_applications(
            "network_123", "profile_1", ["app_1", "app_2"]
        )

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "PUT"
        assert call_args.kwargs["json"] == {"applications": ["app_1", "app_2"]}
        assert call_args.args[1].endswith(
            "/networks/network_123/dns_policies/profiles/profile_1/applications/blocked"
        )

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write(self, dns_policies_api, mock_session, caplog):
        """Test the write logs the unconfirmed-write warning."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.set_profile_blocked_applications(
                "network_123", "profile_1", ["app_1"]
            )

        assert any("set blocked applications for profile" in m for m in caplog.messages)

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api):
        """Test raises when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.set_profile_blocked_applications(
                "network_123", "profile_1", ["app_1"]
            )


_PREMIUM_REFUSAL = {"meta": {"code": 402, "error": "error.premium.user_not_subscribed"}}


class TestSetNetworkAdBlock:
    """Tests for set_network_ad_block."""

    P1 = "/2.2/networks/network_123/profiles/p1"
    P2 = "/2.2/networks/network_123/profiles/p2"

    @pytest.mark.asyncio
    async def test_network_wide_body_omits_profiles(self, dns_policies_api, mock_session):
        """Test the body is exactly {'enable': True} and the request is a POST."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_network_ad_block("network_123", True)

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1].endswith("/2.2/networks/network_123/dns_policies/adblock")
        assert call_args.kwargs["json"] == {"enable": True}

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        envelope = api_success_response({})
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.set_network_ad_block("network_123", False)

        assert result == envelope

    @pytest.mark.asyncio
    async def test_bare_ids_normalised_to_paths(self, dns_policies_api, mock_session):
        """Test bare profile ids are sent as host-relative profile paths."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_network_ad_block("network_123", True, profiles=["p1", "p2"])

        assert mock_session.request.call_args.kwargs["json"] == {
            "enable": True,
            "profiles": [self.P1, self.P2],
        }

    @pytest.mark.asyncio
    async def test_paths_and_absolute_urls_normalised(self, dns_policies_api, mock_session):
        """Test an API path and an absolute URL normalise to the same path form."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_network_ad_block(
            "network_123",
            True,
            profiles=[self.P1, "https://api-user.e2ro.com/2.2/networks/network_123/profiles/p2"],
        )

        assert mock_session.request.call_args.kwargs["json"] == {
            "enable": True,
            "profiles": [self.P1, self.P2],
        }

    @pytest.mark.asyncio
    async def test_empty_profiles_list_sent_as_empty_list(self, dns_policies_api, mock_session):
        """Test an empty list is sent as [] rather than omitted."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_network_ad_block("network_123", True, profiles=[])

        assert mock_session.request.call_args.kwargs["json"] == {"enable": True, "profiles": []}

    @pytest.mark.parametrize(
        "profile",
        [
            "/2.2/networks/other_network/profiles/p1",
            "/2.2/account",
            "/2.2/networks/network_123/devices/d1",
            "",
        ],
    )
    @pytest.mark.asyncio
    async def test_foreign_profile_reference_rejected_before_request(
        self, dns_policies_api, mock_session, profile
    ):
        """Test a reference to another network or resource family never reaches the wire."""
        with pytest.raises(EeroValidationException):
            await dns_policies_api.set_network_ad_block("network_123", True, profiles=[profile])
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_prefers_parent_url(self, dns_policies_api, mock_session):
        """Test the parent's own url is used as the base instead of the template."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))
        parent = {"url": "/2.3/networks/network_123"}

        await dns_policies_api.set_network_ad_block("network_123", True, parent=parent)

        call_args = mock_session.request.call_args
        assert call_args.args[1].endswith("/2.3/networks/network_123/dns_policies/adblock")
        assert call_args.kwargs["json"] == {"enable": True}

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write(self, dns_policies_api, mock_session, caplog):
        """Test the write logs the unconfirmed-write warning exactly once."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.set_network_ad_block("network_123", True)

        matches = [m for m in caplog.messages if "set network ad block for network" in m]
        assert len(matches) == 1

    @pytest.mark.asyncio
    async def test_premium_refusal_raises(self, dns_policies_api, mock_session):
        """Test the transport's premium refusal propagates unchanged."""
        mock_session.request.return_value = create_mock_response(402, _PREMIUM_REFUSAL)

        with pytest.raises(EeroPremiumRequiredException):
            await dns_policies_api.set_network_ad_block("network_123", True)

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api, mock_session):
        """Test raises before any request when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.set_network_ad_block("network_123", True)
        mock_session.request.assert_not_called()


class TestSetNetworkBlockMalware:
    """Tests for set_network_block_malware and its keyed helper."""

    @pytest.mark.parametrize("enabled", [True, False])
    @pytest.mark.asyncio
    async def test_body_and_url(self, dns_policies_api, mock_session, enabled):
        """Test the body is exactly {'block_malware': enabled} sent by POST."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_network_block_malware("network_123", enabled)

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1].endswith("/2.2/networks/network_123/dns_policies/network")
        assert call_args.kwargs["json"] == {"block_malware": enabled}

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        envelope = api_success_response({})
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.set_network_block_malware("network_123", True)

        assert result == envelope

    @pytest.mark.asyncio
    async def test_prefers_parent_url(self, dns_policies_api, mock_session):
        """Test the parent's own url is used as the base instead of the template."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))
        parent = {"url": "/2.3/networks/network_123"}

        await dns_policies_api.set_network_block_malware("network_123", True, parent=parent)

        call_args = mock_session.request.call_args
        assert call_args.args[1].endswith("/2.3/networks/network_123/dns_policies/network")

    @pytest.mark.asyncio
    async def test_unknown_key_rejected_before_request(self, dns_policies_api, mock_session):
        """Test an unknown key raises before any request, since the API would discard it."""
        with pytest.raises(EeroValidationException, match="block_malware"):
            await dns_policies_api._set_network_dns_policy("network_123", "block_malwre", True)
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write(self, dns_policies_api, mock_session, caplog):
        """Test the write logs the unconfirmed-write warning exactly once."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.set_network_block_malware("network_123", True)

        matches = [
            m for m in caplog.messages if "set network DNS policy block_malware for network" in m
        ]
        assert len(matches) == 1

    @pytest.mark.asyncio
    async def test_premium_refusal_raises(self, dns_policies_api, mock_session):
        """Test the transport's premium refusal propagates unchanged."""
        mock_session.request.return_value = create_mock_response(402, _PREMIUM_REFUSAL)

        with pytest.raises(EeroPremiumRequiredException):
            await dns_policies_api.set_network_block_malware("network_123", True)

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api, mock_session):
        """Test raises before any request when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.set_network_block_malware("network_123", True)
        mock_session.request.assert_not_called()


# ========================== Profile DNS policies ==========================

_PROFILE_URL_TAIL = "/2.2/networks/network_123/dns_policies/profiles/profile_1"

_LEGACY_FLAGS = {
    "block_pornographic_content",
    "block_illegal_content",
    "block_violent_content",
    "safe_search_enabled",
}


class TestGetProfileDnsPolicies:
    """Tests for get_profile_dns_policies."""

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        envelope = api_success_response(
            {
                "dns_policies": {"safe_search_enabled": False},
                "unified_content_filters": {
                    "is_content_filters_set": True,
                    "dns_policies": {"block_gaming_content": True},
                },
                "blocked_applications": [],
            }
        )
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.get_profile_dns_policies("network_123", "profile_1")

        assert result == envelope

    @pytest.mark.asyncio
    async def test_url(self, dns_policies_api, mock_session):
        """Test a bare id is sent as a GET to the literal path."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.get_profile_dns_policies("network_123", "profile_1")

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "GET"
        assert call_args.args[1].endswith(_PROFILE_URL_TAIL)

    @pytest.mark.parametrize(
        "reference",
        [
            "/2.2/networks/network_123/profiles/profile_1",
            "https://api-user.e2ro.com/2.2/networks/network_123/profiles/profile_1",
            "x/profile_1",
        ],
        ids=["path", "absolute-url", "trailing-segment"],
    )
    @pytest.mark.asyncio
    async def test_reference_normalised_to_trailing_id(
        self, dns_policies_api, mock_session, reference
    ):
        """Test path and absolute-URL references resolve to the same URL as a bare id."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.get_profile_dns_policies("network_123", reference)

        assert mock_session.request.call_args.args[1].endswith(_PROFILE_URL_TAIL)

    @pytest.mark.parametrize("profile_id", ["", "/", "..", "a?b", "a b"])
    @pytest.mark.asyncio
    async def test_invalid_profile_id_rejected(self, dns_policies_api, mock_session, profile_id):
        """Test an invalid profile id raises before any request."""
        with pytest.raises(EeroValidationException):
            await dns_policies_api.get_profile_dns_policies("network_123", profile_id)
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api, mock_session):
        """Test raises when not authenticated, with no request."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.get_profile_dns_policies("network_123", "profile_1")
        mock_session.request.assert_not_called()


class TestProfileContentFilterFlags:
    """Tests for the PROFILE_CONTENT_FILTER_FLAGS constant."""

    def test_exactly_the_ten_unified_names(self):
        """Test the allowed set is exactly the ten unified flags."""
        assert PROFILE_CONTENT_FILTER_FLAGS == {
            "block_gaming_content",
            "block_illegal_content",
            "block_messaging_content",
            "block_pornographic_content",
            "block_shopping_content",
            "block_social_content",
            "block_streaming_content",
            "block_violent_content",
            "safe_search_enabled",
            "youtube_restricted",
        }
        assert len(PROFILE_CONTENT_FILTER_FLAGS) == 10

    def test_legacy_four_are_a_subset(self):
        """Test the four legacy flags are among the ten."""
        assert _LEGACY_FLAGS <= PROFILE_CONTENT_FILTER_FLAGS

    def test_network_level_switches_excluded(self):
        """Test the network-level switches are not profile content filters."""
        assert "ad_block" not in PROFILE_CONTENT_FILTER_FLAGS
        assert "block_malware" not in PROFILE_CONTENT_FILTER_FLAGS


class TestSetProfileContentFilters:
    """Tests for set_profile_content_filters."""

    @pytest.mark.asyncio
    async def test_body_and_url(self, dns_policies_api, mock_session):
        """Test a single flag is POSTed flat to the profile's dns_policies URL."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_profile_content_filters(
            "network_123", "profile_1", {"block_gaming_content": True}
        )

        call_args = mock_session.request.call_args
        assert call_args.args[0] == "POST"
        assert call_args.args[1].endswith(_PROFILE_URL_TAIL)
        assert call_args.kwargs["json"] == {"block_gaming_content": True}
        mock_session.request.assert_called_once()

    @pytest.mark.parametrize("enabled", [True, False])
    @pytest.mark.parametrize("flag", sorted(PROFILE_CONTENT_FILTER_FLAGS))
    @pytest.mark.asyncio
    async def test_every_flag_accepted_with_both_states(
        self, dns_policies_api, mock_session, flag, enabled
    ):
        """Test each of the ten flags is accepted with True and False."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_profile_content_filters(
            "network_123", "profile_1", {flag: enabled}
        )

        assert mock_session.request.call_args.kwargs["json"] == {flag: enabled}

    @pytest.mark.asyncio
    async def test_multiple_flags_sent_exactly(self, dns_policies_api, mock_session):
        """Test several flags are sent together and nothing else is added."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))
        filters = {"safe_search_enabled": True, "block_social_content": False}

        await dns_policies_api.set_profile_content_filters("network_123", "profile_1", filters)

        assert mock_session.request.call_args.kwargs["json"] == {
            "safe_search_enabled": True,
            "block_social_content": False,
        }

    @pytest.mark.asyncio
    async def test_input_not_mutated_and_not_sent_by_reference(
        self, dns_policies_api, mock_session
    ):
        """Test the caller's mapping is unchanged and the body is a new dict."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))
        filters = {"safe_search_enabled": True}

        await dns_policies_api.set_profile_content_filters("network_123", "profile_1", filters)

        assert filters == {"safe_search_enabled": True}
        assert mock_session.request.call_args.kwargs["json"] is not filters

    @pytest.mark.asyncio
    async def test_read_only_mapping_accepted(self, dns_policies_api, mock_session):
        """Test a non-dict Mapping is accepted and sent as a plain dict."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_profile_content_filters(
            "network_123", "profile_1", MappingProxyType({"youtube_restricted": True})
        )

        body = mock_session.request.call_args.kwargs["json"]
        assert type(body) is dict
        assert body == {"youtube_restricted": True}

    @pytest.mark.asyncio
    async def test_profile_path_reference_normalised(self, dns_policies_api, mock_session):
        """Test a profile path resolves to the same URL as a bare id."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        await dns_policies_api.set_profile_content_filters(
            "network_123",
            "/2.2/networks/network_123/profiles/profile_1",
            {"safe_search_enabled": True},
        )

        assert mock_session.request.call_args.args[1].endswith(_PROFILE_URL_TAIL)

    @pytest.mark.asyncio
    async def test_returns_raw_envelope(self, dns_policies_api, mock_session):
        """Test the raw envelope is returned unchanged."""
        envelope = api_success_response({"anything": 1})
        mock_session.request.return_value = create_mock_response(200, envelope)

        result = await dns_policies_api.set_profile_content_filters(
            "network_123", "profile_1", {"safe_search_enabled": True}
        )

        assert result == envelope

    @pytest.mark.parametrize(
        "filters, match",
        [
            ({}, "at least one"),
            (None, "mapping"),
            ([("safe_search_enabled", True)], "mapping"),
            ({"block_gamming_content": True}, "block_gamming_content"),
            ({"ad_block": True}, "ad_block"),
            ({"block_malware": True}, "block_malware"),
            ({"safe_search_enabled": 1}, "safe_search_enabled"),
            ({"safe_search_enabled": 0}, "safe_search_enabled"),
            ({"safe_search_enabled": "true"}, "safe_search_enabled"),
            ({"safe_search_enabled": None}, "safe_search_enabled"),
        ],
        ids=[
            "empty",
            "none",
            "list-of-pairs",
            "typo-key",
            "ad_block",
            "block_malware",
            "int-1",
            "int-0",
            "str-true",
            "none-value",
        ],
    )
    @pytest.mark.asyncio
    async def test_invalid_input_rejected_before_any_io(
        self, dns_policies_api, mock_session, filters, match
    ):
        """Test validation fails before the token is fetched and before any request."""
        with pytest.raises(EeroValidationException, match=match):
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", filters  # type: ignore[arg-type]
            )

        dns_policies_api._auth_api.get_auth_token.assert_not_awaited()
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_unknown_key_message_lists_allowed_names(self, dns_policies_api, mock_session):
        """Test the unknown-key error names the allowed flags."""
        with pytest.raises(EeroValidationException) as exc_info:
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", {"block_gamming_content": True}
            )

        assert "block_gaming_content" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_all_unknown_keys_reported_together(self, dns_policies_api, mock_session):
        """Test every unknown name appears in one message, even beside a valid one."""
        with pytest.raises(EeroValidationException) as exc_info:
            await dns_policies_api.set_profile_content_filters(
                "network_123",
                "profile_1",
                {"safe_search_enabled": True, "bogus_one": True, "bogus_two": False},
            )

        message = str(exc_info.value)
        assert "bogus_one" in message
        assert "bogus_two" in message
        mock_session.request.assert_not_called()

    @pytest.mark.asyncio
    async def test_warns_uncharacterised_write_once_without_identifiers(
        self, dns_policies_api, mock_session, caplog
    ):
        """Test exactly one warning is logged and it carries no network or profile id."""
        mock_session.request.return_value = create_mock_response(200, api_success_response({}))

        with caplog.at_level(logging.WARNING):
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", {"safe_search_enabled": True}
            )

        matches = [m for m in caplog.messages if "set content filters for profile on network" in m]
        assert len(matches) == 1
        assert "network_123" not in matches[0]
        assert "profile_1" not in matches[0]

    @pytest.mark.asyncio
    async def test_premium_refusal_raises(self, dns_policies_api, mock_session):
        """Test the transport's premium refusal propagates unchanged."""
        mock_session.request.return_value = create_mock_response(402, _PREMIUM_REFUSAL)

        with pytest.raises(EeroPremiumRequiredException):
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", {"safe_search_enabled": True}
            )

    @pytest.mark.asyncio
    async def test_server_error_not_retried(self, dns_policies_api, mock_session):
        """Test a 500 propagates after exactly one request."""
        mock_session.request.return_value = create_mock_response(500, None, "Internal Server Error")

        with pytest.raises(EeroAPIException):
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", {"safe_search_enabled": True}
            )

        assert mock_session.request.call_count == 1

    @pytest.mark.asyncio
    async def test_not_authenticated(self, dns_policies_api, mock_session):
        """Test raises before any request when not authenticated."""
        dns_policies_api._auth_api.get_auth_token = AsyncMock(return_value=None)

        with pytest.raises(EeroAuthenticationException, match="Not authenticated"):
            await dns_policies_api.set_profile_content_filters(
                "network_123", "profile_1", {"safe_search_enabled": True}
            )
        mock_session.request.assert_not_called()
