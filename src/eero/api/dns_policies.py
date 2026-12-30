"""DNS Policies API for Eero.

IMPORTANT: This module returns RAW responses from the Eero Cloud API.
All data extraction, field mapping, and transformation must be done by downstream clients.

This family is a premium (Eero Plus / Eero Secure) feature and replaces the
profile-level content-filter, block-list, and blocked-applications fields
that ``ProfilesAPI`` used to write -- those fields never persisted on a
profile (see ``profiles.py``); this resource family is where content
filtering, domain allow/block lists, and per-profile application blocking
actually live.

Three read operations are live-verified: `get_advanced_content_filter`,
`get_profile_applications` and `get_profile_dns_policies`. One write is
live-verified: `set_profile_content_filters` (2026-12-30, by read-back; see
its docstring for the limits). Every other write in this module is
unverified: its request shape follows the API's own field declarations, it
has not been confirmed against a live network, and it logs one warning via
`warn_uncharacterised_write` before it is issued. For every write, follow the
read-compare-skip discipline and never retry a failed write in a loop.

The network-level switches `set_network_ad_block` (``dns_policies/adblock``)
and `set_network_block_malware` (``dns_policies/network``) are literal
sub-paths of the network URL that no envelope publishes as a link; they are
exposed because a downstream integration has sent them for years, and they
remain uncharacterised writes.

The profile-level content-category flags (``dns_policies/profiles/{id}``)
are read with `get_profile_dns_policies` and written with
`set_profile_content_filters`, a literal sub-path that no envelope publishes
as a link. The write accepts only `PROFILE_CONTENT_FILTER_FLAGS` and requires
the DNS-policy subsystem to be enabled (``premium_dns.dns_policies_enabled``).

Removal on the list-mutation endpoints below is expressed through the
API's own ``is_delete`` field on a PUT -- there is no DELETE verb for these
resources.
"""

from typing import Any, Dict, FrozenSet, List, Mapping, Optional
from urllib.parse import urlsplit

from ..const import API_ENDPOINT, API_VERSION_DEFAULT
from ..exceptions import EeroAuthenticationException, EeroValidationException
from ..logging import get_secure_logger
from ._params import require_bool, resolve_nested_url, resolve_network_url
from ._writes import as_envelope, warn_uncharacterised_write
from .auth import AuthAPI
from .base import AuthenticatedAPI, id_from_url
from .links import sub_resource_url

_LOGGER = get_secure_logger(__name__)

#: Body keys the network-level ``dns_policies/network`` switch accepts. The
#: API silently discards unknown keys with a 200, so this is checked
#: client-side before any request.
_NETWORK_DNS_POLICY_KEYS = frozenset({"block_malware"})

#: The content-category flags the profile DNS-policy write accepts. These are
#: the ten booleans under ``unified_content_filters.dns_policies`` in the
#: profile's DNS-policy read; the four legacy flags (``data.dns_policies``:
#: ``block_pornographic_content``, ``block_illegal_content``,
#: ``block_violent_content``, ``safe_search_enabled``) are a subset. The API
#: discards unknown keys with a 200, so this is checked client-side before any
#: request.
PROFILE_CONTENT_FILTER_FLAGS: FrozenSet[str] = frozenset(
    {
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
)


def _validate_profile_content_filters(filters: object) -> Dict[str, bool]:
    """Validate a content-filter mapping and return a fresh copy of it.

    Args:
        filters: The caller's flag name -> state mapping.

    Returns:
        A new plain dict with the same entries; the input is never mutated.

    Raises:
        EeroValidationException: If ``filters`` is not a mapping, is empty,
            names flags outside `PROFILE_CONTENT_FILTER_FLAGS` (all are
            reported at once), or has a value that is not a ``bool``.
    """
    if not isinstance(filters, Mapping):
        raise EeroValidationException("filters", "must be a mapping of flag name to bool")
    if not filters:
        raise EeroValidationException("filters", "must name at least one flag")
    unknown = sorted(repr(key) for key in filters if key not in PROFILE_CONTENT_FILTER_FLAGS)
    if unknown:
        raise EeroValidationException(
            "filters",
            f"unknown flag(s) {', '.join(unknown)}; "
            f"must be among {sorted(PROFILE_CONTENT_FILTER_FLAGS)}",
        )
    for key, value in filters.items():
        require_bool(f"filters[{key!r}]", value)
    return dict(filters)


def _payload(required: Dict[str, Any], **optional: Any) -> Dict[str, Any]:
    """Build a request body from required fields plus only the supplied optional ones.

    Args:
        required: Fields that are always present in the body.
        optional: Fields included only when their value is not ``None``.

    Returns:
        A new dict containing ``required`` plus every ``optional`` entry
        whose value is not ``None``.
    """
    payload = dict(required)
    for key, value in optional.items():
        if value is not None:
            payload[key] = value
    return payload


class DnsPoliciesAPI(AuthenticatedAPI):
    """DNS Policies API for Eero.

    Manages the advanced content filter, network- and profile-level domain
    allow/block lists, per-profile blocked applications, and the
    network-level ad-block and malware switches, and per-profile
    content-category filters. All methods
    return raw, unmodified JSON responses from the Eero Cloud API.
    Response format: {"meta": {...}, "data": {...}}
    """

    def __init__(self, auth_api: AuthAPI) -> None:
        """Initialize the DnsPoliciesAPI.

        Args:
            auth_api: Authentication API instance
        """
        super().__init__(auth_api, API_ENDPOINT)

    def _profile_applications_url(self, network_id: str, profile_id: str) -> str:
        """Resolve a profile's applications resource URL.

        A profile path/URL (e.g. ``/2.2/networks/{network}/profiles/{id}``)
        cannot be mapped onto the ``dns_policies/profiles/{id}`` sub-tree by
        substitution -- the two resource families share only the trailing
        id. ``profile_id`` is therefore first normalised to that trailing
        id via ``id_from_url`` (a no-op for an already-bare id), then
        validated and appended as a literal path segment.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.

        Returns:
            The absolute URL of the profile's applications resource.
        """
        return resolve_nested_url(
            network_id,
            id_from_url(profile_id),
            prefix="dns_policies/profiles",
            suffix="/applications",
        )

    def _profile_applications_blocked_url(self, network_id: str, profile_id: str) -> str:
        """Resolve a profile's blocked-applications resource URL.

        See `_profile_applications_url` for why ``profile_id`` is first
        normalised to its trailing id via ``id_from_url``.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.

        Returns:
            The absolute URL of the profile's blocked-applications resource.
        """
        return resolve_nested_url(
            network_id,
            id_from_url(profile_id),
            prefix="dns_policies/profiles",
            suffix="/applications/blocked",
        )

    def _profile_dns_policies_url(self, network_id: str, profile_id: str) -> str:
        """Resolve a profile's DNS-policy resource URL.

        See `_profile_applications_url` for why ``profile_id`` is first
        normalised to its trailing id via ``id_from_url``.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.

        Returns:
            The absolute URL of the profile's DNS-policy resource.
        """
        return resolve_nested_url(
            network_id, id_from_url(profile_id), prefix="dns_policies/profiles"
        )

    async def get_advanced_content_filter(
        self, network_id: str, *, parent: Optional[Mapping[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get the network's advanced content filter allow/block lists.

        GETs the network's ``advanced_content_filter`` link. Live-verified.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published ``advanced_content_filter``
                link is used instead of the default template. Read only;
                never mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": {"allowed_list": [...],
            "blocked_list": [...]}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/advanced_content_filter",
            link="advanced_content_filter",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        _LOGGER.debug("Getting advanced content filter for network %s", network_id)
        return await self.get(url, auth_token=auth_token)

    async def allow_domain(
        self,
        network_id: str,
        domain: str,
        *,
        add_cname: Optional[bool] = None,
        reason_to_allow: Optional[int] = None,
        is_delete: Optional[bool] = None,
        keep_profiles: Optional[List[str]] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add (or remove) a domain from the network-wide allow list.

        PUTs a JSON body to the network's ``dns_policies/network/allowed``
        resource. Only ``domain`` plus whichever optional fields are
        supplied are sent; unsupplied optional fields are omitted from the
        request entirely. Set ``is_delete=True`` to remove the domain --
        the API expresses removal on this endpoint through this field, not
        a DELETE verb.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domain: The domain to allow (or, with ``is_delete=True``, remove
                from the allow list).
            add_cname: Optional; whether to also allow the domain's CNAME
                chain. Omitted from the request when ``None``.
            reason_to_allow: Optional integer reason code. Omitted from the
                request when ``None``.
            is_delete: Optional; ``True`` removes the domain instead of
                adding it. Omitted from the request when ``None``.
            keep_profiles: Optional list of profile IDs/URLs whose own
                allow-list entries should be preserved. Omitted from the
                request when ``None``.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": {"cnames": [...],
            "profile_list": [...]}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/network/allowed",
            link="dns_policies_network_allowed",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        payload = _payload(
            {"domain": domain},
            add_cname=add_cname,
            reason_to_allow=reason_to_allow,
            is_delete=is_delete,
            keep_profiles=keep_profiles,
        )
        warn_uncharacterised_write(_LOGGER, "allow domain for network")
        return await self.put(url, auth_token=auth_token, json=payload)

    async def allow_cnames(
        self,
        network_id: str,
        domains: List[str],
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Allow a list of CNAME domains network-wide.

        PUTs a JSON body (``{"domains": [...]}``) to the network's
        ``dns_policies/network/allowed/cnames`` resource. This endpoint
        declares only the ``domains`` field -- no ``is_delete`` or
        ``keep_profiles``.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domains: The CNAME domains to allow.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/network/allowed/cnames",
            link="dns_policies_network_allowed_cnames",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        warn_uncharacterised_write(_LOGGER, "allow CNAMEs for network")
        return await self.put(url, auth_token=auth_token, json={"domains": domains})

    async def block_domain(
        self,
        network_id: str,
        domain: str,
        *,
        is_delete: Optional[bool] = None,
        keep_profiles: Optional[List[str]] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add (or remove) a domain from the network-wide block list.

        PUTs a JSON body to the network's ``dns_policies/network/blocked``
        resource. Only ``domain`` plus whichever optional fields are
        supplied are sent. Set ``is_delete=True`` to remove the domain from
        the block list instead of adding it -- there is no DELETE verb for
        this resource.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domain: The domain to block (or, with ``is_delete=True``, remove
                from the block list).
            is_delete: Optional; ``True`` removes the domain instead of
                blocking it. Omitted from the request when ``None``.
            keep_profiles: Optional list of profile IDs/URLs whose own
                block-list entries should be preserved. Omitted from the
                request when ``None``.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/network/blocked",
            link="dns_policies_network_blocked",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        payload = _payload({"domain": domain}, is_delete=is_delete, keep_profiles=keep_profiles)
        warn_uncharacterised_write(_LOGGER, "block domain for network")
        return await self.put(url, auth_token=auth_token, json=payload)

    async def allow_domain_for_profiles(
        self,
        network_id: str,
        domain: str,
        *,
        profiles: List[str],
        override: Optional[bool] = None,
        add_cname: Optional[bool] = None,
        reason_to_allow: Optional[int] = None,
        is_delete: Optional[bool] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add (or remove) a domain from one or more profiles' allow lists.

        PUTs a JSON body to the network's ``dns_policies/profiles/allowed``
        resource. ``domain`` and ``profiles`` are always sent; the
        remaining fields are sent only when supplied. Set ``is_delete=True``
        to remove the domain instead of adding it -- there is no DELETE
        verb for this resource.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domain: The domain to allow (or, with ``is_delete=True``, remove).
            profiles: The profile IDs/URLs the write applies to.
            override: Optional; whether this entry overrides a conflicting
                network-wide entry. Omitted from the request when ``None``.
            add_cname: Optional; whether to also allow the domain's CNAME
                chain. Omitted from the request when ``None``.
            reason_to_allow: Optional integer reason code. Omitted from the
                request when ``None``.
            is_delete: Optional; ``True`` removes the domain instead of
                adding it. Omitted from the request when ``None``.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": {"cnames": [...],
            "profile_list": [...]}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/profiles/allowed",
            link="dns_policies_profiles_allowed",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        payload = _payload(
            {"domain": domain, "profiles": profiles},
            override=override,
            add_cname=add_cname,
            reason_to_allow=reason_to_allow,
            is_delete=is_delete,
        )
        warn_uncharacterised_write(_LOGGER, "allow domain for profiles on network")
        return await self.put(url, auth_token=auth_token, json=payload)

    async def allow_cnames_for_profiles(
        self,
        network_id: str,
        domains: List[str],
        *,
        profiles: List[str],
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Allow a list of CNAME domains for one or more profiles.

        PUTs a JSON body (``{"domains": [...], "profiles": [...]}``) to the
        network's ``dns_policies/profiles/allowed/cnames`` resource. This
        endpoint declares only ``domains`` and ``profiles``.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domains: The CNAME domains to allow.
            profiles: The profile IDs/URLs the write applies to.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/profiles/allowed/cnames",
            link="dns_policies_profiles_allowed_cnames",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        warn_uncharacterised_write(_LOGGER, "allow CNAMEs for profiles on network")
        return await self.put(
            url, auth_token=auth_token, json={"domains": domains, "profiles": profiles}
        )

    async def block_domain_for_profiles(
        self,
        network_id: str,
        domain: str,
        *,
        profiles: List[str],
        is_delete: Optional[bool] = None,
        override: Optional[bool] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add (or remove) a domain from one or more profiles' block lists.

        PUTs a JSON body to the network's ``dns_policies/profiles/blocked``
        resource. ``domain`` and ``profiles`` are always sent; ``is_delete``
        and ``override`` are sent only when supplied. Set ``is_delete=True``
        to remove the domain instead of blocking it -- there is no DELETE
        verb for this resource.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            domain: The domain to block (or, with ``is_delete=True``, remove).
            profiles: The profile IDs/URLs the write applies to.
            is_delete: Optional; ``True`` removes the domain instead of
                blocking it. Omitted from the request when ``None``.
            override: Optional; whether this entry overrides a conflicting
                network-wide entry. Omitted from the request when ``None``.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published link is used instead of
                the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network_id,
            "networks/{id}/dns_policies/profiles/blocked",
            link="dns_policies_profiles_blocked",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        payload = _payload(
            {"domain": domain, "profiles": profiles}, is_delete=is_delete, override=override
        )
        warn_uncharacterised_write(_LOGGER, "block domain for profiles on network")
        return await self.put(url, auth_token=auth_token, json=payload)

    async def get_profile_applications(self, network_id: str, profile_id: str) -> Dict[str, Any]:
        """Get the applications a profile can block, and which are blocked.

        GETs ``networks/{id}/dns_policies/profiles/{profile}/applications``.
        Live-verified.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.

        Returns:
            Raw API response: {"meta": {...}, "data": {"applications": [...],
            "categories_list": [...]}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._profile_applications_url(network_id, profile_id)
        _LOGGER.debug(
            "Getting blockable applications for profile %s in network %s",
            profile_id,
            network_id,
        )
        return await self.get(url, auth_token=auth_token)

    async def set_profile_blocked_applications(
        self, network_id: str, profile_id: str, applications: List[str]
    ) -> Dict[str, Any]:
        """Set the applications blocked for a profile.

        PUTs a JSON body (``{"applications": [...]}``) to
        ``networks/{id}/dns_policies/profiles/{profile}/applications/blocked``.
        This replaces the full blocked-applications list for the profile.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.
            applications: The application identifiers to block.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._profile_applications_blocked_url(network_id, profile_id)
        warn_uncharacterised_write(_LOGGER, "set blocked applications for profile on network")
        return await self.put(url, auth_token=auth_token, json={"applications": applications})

    async def get_profile_dns_policies(self, network_id: str, profile_id: str) -> Dict[str, Any]:
        """Get a profile's complete DNS-policy settings.

        GETs ``networks/{id}/dns_policies/profiles/{profile}``. Live-verified
        on 2026-12-01 on one network without Eero Plus (200, one empty
        profile). The response carries both generations of the content-category flags: the
        legacy four under ``data.dns_policies`` and the ten unified flags under
        ``data.unified_content_filters.dns_policies``, plus the profile's
        advanced allow/block lists, ad-block settings and blocked
        applications. This is the read-back for `set_profile_content_filters`.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.

        Returns:
            Raw API response: {"meta": {...}, "data": {"dns_policies": {...},
            "unified_content_filters": {"is_content_filters_set": bool,
            "dns_policies": {...}}, "advanced_content_filters": {...},
            "ad_block_settings": {...}, "blocked_applications": [...], ...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``profile_id`` is not a valid profile
                reference
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._profile_dns_policies_url(network_id, profile_id)
        _LOGGER.debug("Getting DNS policies for profile %s in network %s", profile_id, network_id)
        return await self.get(url, auth_token=auth_token)

    async def set_profile_content_filters(
        self, network_id: str, profile_id: str, filters: Mapping[str, bool]
    ) -> Dict[str, Any]:
        """Set content-category filters for a profile - returns raw Eero API response.

        POSTs a flat JSON object of booleans (for example
        ``{"block_gaming_content": true}``) to
        ``networks/{id}/dns_policies/profiles/{profile}``. Only the supplied
        flags are sent; in testing, the others kept their stored values. Keys
        must be in `PROFILE_CONTENT_FILTER_FLAGS` and values must be ``bool``:
        the API discards unknown keys with a 200, so both are checked
        client-side before any request.

        This path is a literal sub-path of the network URL that no envelope
        publishes as a link.

        .. note::
            Live-verified 2026-12-30 by read-back on one network with Eero
            Plus active and ``premium_dns.dns_policies_enabled`` true: each of
            the ten flags was switched on and off, one at a time, every
            read-back matched, and no other flag changed. No restart was seen in
            that test (the first write was watched for nine minutes), which is
            not a guarantee for other networks. Actual blocking was confirmed
            only for ``block_streaming_content``: on a phone, YouTube and
            Netflix were blocked while it was on, and YouTube worked again
            after it was off. For the other nine flags, only the stored values
            were confirmed.

        .. warning::
            A 200 alone proves nothing. This is a premium (Eero Plus / Eero
            Secure) feature and applies only when the network's DNS-policy
            subsystem is enabled (``premium_dns.dns_policies_enabled`` on
            `get_network`). Observed 2026-12-03 with ``dns_policies_enabled``
            false: the write returned 2xx and the read-back was unchanged.
            ``capabilities.<name>.capable`` (for example
            ``capabilities.unified_content_filters.capable`` or
            ``capabilities.premium.capable``) only means the feature is
            available, not that it is on, and is not the same as
            ``premium_dns.dns_policies_enabled``. Read
            `get_profile_dns_policies` first, compare against
            ``data.unified_content_filters.dns_policies``, send only the flags
            that differ, and read back afterwards. Never retry a failed write
            in a loop.

        Args:
            network_id: ID of the network the profile belongs to.
            profile_id: The profile's bare ID, path, or absolute URL.
            filters: Flag name -> desired state, one or more of
                `PROFILE_CONTENT_FILTER_FLAGS`. Not mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroValidationException: If ``filters`` is not a mapping, is
                empty, names an unknown flag, or has a non-bool value, or if
                ``profile_id`` or ``network_id`` is invalid
            EeroAuthenticationException: If not authenticated
            EeroPremiumRequiredException: If the API reports that premium
                (Eero Plus/Secure) is required; the API may instead return 200
                and change nothing, so read back to confirm
            EeroAPIException: If the API returns an error
        """
        body = _validate_profile_content_filters(filters)

        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._profile_dns_policies_url(network_id, profile_id)
        return await self.post(url, auth_token=auth_token, json=body)

    def _profile_paths(self, network_id: str, profiles: List[str]) -> List[str]:
        """Normalise profile references to host-relative profile paths.

        The ad-block endpoint takes profile references as host-relative
        paths (``/2.2/networks/{network}/profiles/{profile}``), not ids.
        Each entry may be a bare id, an API-returned path, or an absolute
        URL on the API host. `resolve_nested_url` validates each entry
        (rejecting a path that belongs to another network or another
        resource family) and returns an absolute URL, whose path is taken.

        Args:
            network_id: ID of the network the profiles belong to.
            profiles: The profile references to normalise.

        Returns:
            The host-relative profile paths, in the order given.

        Raises:
            EeroValidationException: If an entry is not a valid profile
                reference for this network.
        """
        return [
            urlsplit(
                resolve_nested_url(
                    network_id, profile, prefix="profiles", version=API_VERSION_DEFAULT
                )
            ).path
            for profile in profiles
        ]

    async def set_network_ad_block(
        self,
        network_id: str,
        enabled: bool,
        *,
        profiles: Optional[List[str]] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Switch ad blocking on or off, network-wide or per profile - returns raw Eero API response.

        POSTs a JSON body to the network's ``dns_policies/adblock``
        resource: ``{"enable": enabled}``, plus ``"profiles"`` when
        ``profiles`` is supplied. The ``profiles`` list REPLACES the
        previous list; an empty list with ``enabled=True`` means
        network-wide. Omit ``profiles`` for the network-wide switch.

        This path is a literal sub-path of the network URL that no envelope
        publishes as a link; it is not in the observed spec and is exposed
        because a downstream integration has sent it for years.

        .. warning::
            This write has not been confirmed against a live network, and it
            is a premium (Eero Plus / Eero Secure) feature. ``capable: true``
            under the network's ``capabilities`` does not mean the
            DNS-policy subsystem is enabled
            (``premium_dns.dns_policies_enabled``). Follow the read-compare-skip
            discipline: read `get_network` (``premium_dns``) first, and only
            issue this write when the stored state differs from the desired
            one. Never retry a failed write in a loop.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            enabled: True to switch ad blocking on, False to switch it off.
            profiles: Optional profile references the switch applies to, each
                a bare id, an API-returned path, or an absolute URL; they
                are sent as ``/2.2/networks/{network}/profiles/{profile}``
                paths. Replaces the previous list. Omitted from the request
                when ``None``; an empty list is sent as ``[]``.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its own ``url`` is used as the base
                instead of the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If a profile reference is not valid for
                this network
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        payload: Dict[str, Any] = {"enable": enabled}
        if profiles is not None:
            payload["profiles"] = self._profile_paths(network_id, profiles)

        base_url = resolve_network_url(network_id, parent, version=API_VERSION_DEFAULT)
        url = f"{base_url}/dns_policies/adblock"
        warn_uncharacterised_write(_LOGGER, "set network ad block for network")
        return await self.post(url, auth_token=auth_token, json=payload)

    async def _set_network_dns_policy(
        self,
        network_id: str,
        key: str,
        value: bool,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """POST one boolean switch to the network's ``dns_policies/network`` resource.

        The API silently discards unknown body keys with a 200, so ``key``
        is checked against `_NETWORK_DNS_POLICY_KEYS` before any request.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            key: The switch to set; one of `_NETWORK_DNS_POLICY_KEYS`.
            value: The desired state of the switch.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its own ``url`` is used as the base
                instead of the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``key`` is not a known switch
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        if key not in _NETWORK_DNS_POLICY_KEYS:
            raise EeroValidationException(
                "key", f"must be one of {sorted(_NETWORK_DNS_POLICY_KEYS)}, got {key!r}"
            )

        base_url = resolve_network_url(network_id, parent, version=API_VERSION_DEFAULT)
        url = f"{base_url}/dns_policies/network"
        warn_uncharacterised_write(_LOGGER, f"set network DNS policy {key} for network")
        return await self.post(url, auth_token=auth_token, json={key: value})

    async def set_network_block_malware(
        self,
        network_id: str,
        enabled: bool,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Switch malware blocking on or off for the network - returns raw Eero API response.

        POSTs ``{"block_malware": enabled}`` to the network's
        ``dns_policies/network`` resource.

        This path is a literal sub-path of the network URL that no envelope
        publishes as a link; it is not in the observed spec and is exposed
        because a downstream integration has sent it for years.

        .. warning::
            This write has not been confirmed against a live network, and it
            is a premium (Eero Plus / Eero Secure) feature. ``capable: true``
            under the network's ``capabilities`` does not mean the
            DNS-policy subsystem is enabled
            (``premium_dns.dns_policies_enabled``). Follow the read-compare-skip
            discipline: read `get_network` (``premium_dns``) first, and only
            issue this write when the stored state differs from the desired
            one. Never retry a failed write in a loop.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            enabled: True to block malware, False to stop blocking it.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its own ``url`` is used as the base
                instead of the default template. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
            EeroAPIException: If the API returns an error
        """
        return await self._set_network_dns_policy(
            network_id, "block_malware", enabled, parent=parent
        )
