"""High-level client for interacting with Eero networks.

IMPORTANT: This module returns RAW responses from the Eero Cloud API.
All data extraction, field mapping, and transformation must be done by downstream clients.
Response format: {"meta": {...}, "data": {...}}
"""

import copy
import logging
import re
import time
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

from aiohttp import ClientSession, ClientTimeout

from .api import EeroAPI
from .api._params import require_bool, require_hour, require_non_empty_string
from .api.base import id_from_url
from .api.schedule import schedule_owner
from .const import DEFAULT_ACCEPT_LANGUAGE
from .exceptions import EeroException

_LOGGER = logging.getLogger(__name__)

# A MAC is 12 hex digits once the ``:``, ``-`` and ``.`` separators are removed.
_MAC_SEPARATORS = str.maketrans("", "", ":-.")
_MAC_HEX = re.compile(r"[0-9a-fA-F]{12}")

#: Cache sections that hold a single entry; every other section maps a
#: caller-derived subkey to an entry. clear_cache() relies on this list rather
#: than inspecting a section's contents, which a subkey such as "data" could
#: imitate.
_SINGLE_ENTRY_SECTIONS = frozenset({"account", "networks"})


class EeroClient:
    """High-level client for interacting with Eero networks.

    All methods return raw, unmodified JSON responses from the Eero Cloud API.
    Response format: {"meta": {...}, "data": {...}}

    Downstream clients must handle:
    - Data extraction from response envelopes
    - Field renaming (e.g., wan_ip → public_ip)
    - Nested data extraction (e.g., geo_ip.isp → isp_name)
    - Status normalization
    - Model validation/conversion

    Cache isolation contract: the in-memory cache and the object returned to
    a caller are independent copies of each other. Every write into the
    cache stores a ``copy.deepcopy`` of the response, and every read from
    the cache returns a fresh ``copy.deepcopy`` of the stored entry
    (including when a cached envelope is reused internally as a domain
    call's ``parent=`` argument). A caller that mutates a dict/list it
    received back from a method on this class can therefore never poison
    the cache, and can never affect a ``parent=`` envelope built from that
    cache on a later call. The one exception -- by design, not oversight --
    is the value returned directly from a fresh (non-cached) domain-API
    call: that object is handed to the caller exactly as the domain API
    produced it, and only the copy stored in the cache is independent of it.

    Cache entries are ``{"data": <response>, "timestamp": <monotonic>}``. An
    expired, cleared or invalidated entry is removed outright rather than
    replaced by a placeholder, so an entry's presence and freshness always
    mean it holds data, whatever the host uptime.

    Session lifecycle: the client can be used as ``async with EeroClient() as
    client`` or opened and released manually with ``__aenter__()`` and
    :meth:`close`. A session the client created is closed and discarded on
    exit, so the same instance may be entered again and gets a fresh session.
    A session passed to the constructor is never closed by the client.
    """

    def __init__(
        self,
        session: Optional[ClientSession] = None,
        cookie_file: Optional[str] = None,
        use_keyring: bool = True,
        cache_timeout: int = 60,
        *,
        send_legacy_cookie: bool = True,
        accept_language: str = DEFAULT_ACCEPT_LANGUAGE,
        user_agent: Optional[str] = None,
        get_retries: int = 0,
    ) -> None:
        """Initialize the EeroClient.

        Args:
            session: Optional aiohttp ClientSession to use for requests
            cookie_file: Optional path to a file for storing authentication cookies
            use_keyring: Whether to use keyring for secure token storage
            cache_timeout: Cache timeout in seconds
            send_legacy_cookie: When True (default), also send the session
                token as the legacy ``s=<token>`` cookie, per request, on
                requests to the configured API host. Exists for compatibility
                with the eero mobile app for one major version and defaults
                on.
            accept_language: Value sent as the ``X-Accept-Language`` header
                on every request. Validated as printable ASCII with no
                CR/LF.
            user_agent: Value sent as the ``User-Agent`` header on every
                request. Defaults to :data:`eero.const.DEFAULT_USER_AGENT`
                when ``None``. The Eero cloud reads this string as the
                client's app version and decides which capabilities to
                advertise from it (see issue #135); pass
                :data:`eero.const.LEGACY_USER_AGENT` to reproduce the
                previous, lower-capability behaviour.
            get_retries: Number of additional attempts for GET requests that
                fail with a transport error or a 5xx response. 0 (default)
                disables retrying. Never applies to writes
                (POST/PUT/DELETE/PATCH).
        """
        self._api = EeroAPI(
            session=session,
            cookie_file=cookie_file,
            use_keyring=use_keyring,
            send_legacy_cookie=send_legacy_cookie,
            accept_language=accept_language,
            user_agent=user_agent,
            get_retries=get_retries,
        )
        self._cache_timeout = cache_timeout
        # Invalidations advance this even when no entry is present: a read may
        # already be in flight and must not restore a pre-write response.
        self._cache_epoch = 0
        self._preferred_network_id: Optional[str] = None
        # True only after set_preferred_network(); a value found by discovery
        # leaves this False and is dropped when the session changes.
        self._preferred_network_explicit = False
        # Keyed sections ("network", "eeros", "devices", "profiles") map a
        # subkey to an entry; single-entry sections ("account", "networks")
        # are absent until stored. An entry is always {"data", "timestamp"}.
        self._cache: Dict[str, Dict] = {
            "network": {},
            "eeros": {},
            "devices": {},
            "profiles": {},
        }

    async def __aenter__(self) -> "EeroClient":
        """Enter async context manager."""
        await self._api.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Exit async context manager."""
        await self._api.__aexit__(exc_type, exc_val, exc_tb)

    async def close(self) -> None:
        """Release the HTTP session this client created, if any.

        For callers that do not use ``async with``. Idempotent: it is a no-op
        when no session was created (never entered, or already closed) and
        when the session was supplied by the caller, which is never closed
        by the SDK.
        """
        await self._api.close()

    @property
    def is_authenticated(self) -> bool:
        """Check if the client is authenticated."""
        return self._api.is_authenticated

    @property
    def credentials_persisted(self) -> bool:
        """Whether the last saved session survived that save.

        ``login()``/``verify()`` return values report the API outcome only.
        This is False when saving the session was accepted but no storage
        backend retained it (for example the default keyring-only setup on a host
        whose keyring is unavailable), so it will not outlive the process.
        """
        return self._api.credentials_persisted

    def _is_cache_valid(self, cache_key: str, subkey: Optional[str] = None) -> bool:
        """Check if a cache entry is valid, pruning it when it has expired.

        Args:
            cache_key: Top-level cache section to check.
            subkey: Entry within the section, or None for a section holding a
                single entry.

        Returns:
            True only for a well-formed entry (a dict with a numeric
            ``timestamp`` and non-None ``data``) younger than the cache
            timeout. A cached response is always a JSON object, so
            ``data is None`` never denotes a valid value. An expired entry is
            removed (the section key for a single-entry section, the subkey
            for a keyed one), so this check has the side effect of evicting
            it; no placeholder is left behind. A malformed or data-less entry
            is reported invalid but left in place; the next store for that
            key replaces it.
        """
        if cache_key not in self._cache:
            return False

        if subkey is None:
            cache_entry = self._cache[cache_key]
        else:
            if subkey not in self._cache[cache_key]:
                return False
            cache_entry = self._cache[cache_key][subkey]

        if not isinstance(cache_entry, dict) or cache_entry.get("data") is None:
            return False
        timestamp = cache_entry.get("timestamp")
        if isinstance(timestamp, bool) or not isinstance(timestamp, (int, float)):
            return False

        if (time.monotonic() - timestamp) < self._cache_timeout:
            return True
        # Expired: drop the stale copy now so a long-lived client does not
        # accumulate entries it will never serve again.
        if subkey is None:
            self._cache.pop(cache_key, None)
        else:
            del self._cache[cache_key][subkey]
        return False

    def _update_cache(
        self, cache_key: str, subkey: Optional[str], data: Any, *, epoch: Optional[int] = None
    ) -> None:
        """Store a deep copy of ``data`` in the cache.

        A deep copy is stored (rather than the object itself) so that any
        later mutation of the object the caller received back from a public
        method can never reach the cached entry. See the cache isolation
        contract in the class docstring.

        Args:
            cache_key: Top-level cache section to write.
            subkey: Entry within the section, or None for a section holding a
                single entry.
            data: The response to store.
            epoch: The ``_cache_epoch`` captured before the read that produced
                ``data``. When given and no longer current, an invalidation
                overtook the read and nothing is stored.
        """
        # The caller still receives its response, but a read started before an
        # invalidation cannot populate the cache for subsequent callers.
        if epoch is not None and epoch != self._cache_epoch:
            return
        current_time = time.monotonic()
        stored = copy.deepcopy(data)

        if subkey is None:
            self._cache[cache_key] = {"data": stored, "timestamp": current_time}
        else:
            if cache_key not in self._cache:
                self._cache[cache_key] = {}
            self._cache[cache_key][subkey] = {"data": stored, "timestamp": current_time}

    def _get_from_cache(self, cache_key: str, subkey: Optional[str] = None) -> Any:
        """Return a deep copy of a cached entry.

        A deep copy is returned (rather than the cached object itself) so
        that a caller mutating the result -- whether it reaches them
        directly or via a ``parent=`` kwarg built from it -- can never
        poison the cache. See the cache isolation contract in the class
        docstring.
        """
        if cache_key not in self._cache:
            return None

        if subkey is None:
            cache_entry = self._cache[cache_key]
        else:
            if subkey not in self._cache[cache_key]:
                return None
            cache_entry = self._cache[cache_key][subkey]

        return copy.deepcopy(cache_entry.get("data"))

    def clear_cache(self) -> None:
        """Clear all cached data.

        Single-entry sections are removed and keyed sections are reset to
        empty, so no entry survives that could be treated as valid. Also
        advances the cache epoch so a read already in flight cannot restore a
        pre-clear response.
        """
        self._cache_epoch += 1
        for cache_key in list(self._cache):
            if cache_key in _SINGLE_ENTRY_SECTIONS:
                del self._cache[cache_key]
            else:
                self._cache[cache_key] = {}

    async def _ensure_network_id(
        self, network_id: Optional[str], auto_discover: bool = True
    ) -> str:
        """Ensure a valid network ID is available.

        Args:
            network_id: Optional network ID provided by caller
            auto_discover: If True, attempt to discover networks when no ID available

        Returns:
            Valid network ID

        Raises:
            EeroException: If no network ID can be determined
        """
        # Use provided ID or fall back to preferred
        resolved_id = network_id or self._preferred_network_id
        if resolved_id:
            return resolved_id

        # Try to auto-discover if enabled
        if auto_discover:
            networks_response = await self.get_networks()
            # Extract networks from raw response
            _, raw_listing = self._networks_listing(networks_response)
            networks = self._listing_items(raw_listing)

            if networks and isinstance(networks[0], dict):
                # Extract ID from URL or id field
                first_network = networks[0]
                net_id = first_network.get("id")
                if not net_id and first_network.get("url"):
                    net_id = first_network["url"].rstrip("/").split("/")[-1]
                if net_id:
                    # The API returns "id" as a JSON integer for some
                    # accounts; always coerce to str to match this method's
                    # declared return type (see issue #137).
                    return str(net_id)

        raise EeroException("No network ID provided and no preferred network set")

    # ==================== Link-aware parent resolution ====================
    #
    # These helpers are the single place the facade looks up a cached
    # envelope to pass as ``parent=`` to a domain method, so that every
    # wrapper below reuses one lookup instead of repeating it. They only
    # ever READ the cache; the returned envelope is never mutated, and the
    # v2.0 raw-response contract is preserved because the envelope itself is
    # forwarded unchanged as a domain method's ``parent`` argument, not
    # merged into anything this facade returns.

    def _network_parent(self, network_id: str) -> Optional[Dict[str, Any]]:
        """Return the cached network envelope for use as ``parent``, if fresh.

        Args:
            network_id: The resolved network ID to look up.

        Returns:
            The cached raw envelope (``{"meta": ..., "data": ...}``) for
            ``network_id``, or ``None`` when nothing fresh is cached for it.
        """
        cache_key = self._network_cache_key(network_id)
        if not self._is_cache_valid("network", cache_key):
            return None
        return self._get_from_cache("network", cache_key)

    def _network_parent_kwargs(self, network_id: str) -> Dict[str, Any]:
        """Build a ``parent=`` kwarg dict from the cached network envelope.

        Args:
            network_id: The resolved network ID to look up.

        Returns:
            ``{"parent": <cached envelope>}`` when a fresh cached network
            envelope is available, otherwise ``{}`` -- so unpacking this
            into a domain call omits the ``parent`` keyword entirely rather
            than passing ``parent=None``.
        """
        parent = self._network_parent(network_id)
        return {"parent": parent} if parent is not None else {}

    def _network_parent_kwargs_or(
        self, network_id: str, parent: Optional[Mapping[str, Any]]
    ) -> Dict[str, Any]:
        """Build a ``parent=`` kwarg dict, preferring an envelope the caller supplied.

        Args:
            network_id: The resolved network ID to look up when the caller
                supplied no ``parent``.
            parent: The caller's own ``parent`` envelope, or ``None``.

        Returns:
            ``{"parent": parent}`` (the caller's object, forwarded unchanged)
            when ``parent`` is not ``None``; otherwise the result of
            :meth:`_network_parent_kwargs`, which may be ``{}``.
        """
        if parent is not None:
            return {"parent": parent}
        return self._network_parent_kwargs(network_id)

    @staticmethod
    def _find_by_id_or_url(envelopes: Any, resource_id: str) -> Optional[Dict[str, Any]]:
        """Find an envelope in a list matching a bare ID by ``id`` or trailing ``url`` segment.

        Args:
            envelopes: The candidate list of raw envelopes (as returned in a
                collection response's ``data`` field), or anything else --
                non-lists yield no match.
            resource_id: The bare ID being searched for.

        Returns:
            The matching envelope (read only; never mutated), or ``None``.
        """
        if not isinstance(envelopes, list):
            return None
        for entry in envelopes:
            if not isinstance(entry, dict):
                continue
            if entry.get("id") == resource_id:
                return entry
            url = entry.get("url")
            if isinstance(url, str) and url.rstrip("/").split("/")[-1] == resource_id:
                return entry
        return None

    def _eero_parent_kwargs(self, network_id: str, eero_id: str) -> Dict[str, Any]:
        """Build a ``parent=`` kwarg dict from the cached eeros list.

        Looks up the cached ``get_eeros`` response for ``network_id`` (only
        if still fresh) and finds the entry matching ``eero_id`` by its
        ``id`` field or the trailing segment of its ``url``.

        Args:
            network_id: The resolved network ID the eero belongs to.
            eero_id: A bare eero ID, API-returned path, or absolute URL.

        Returns:
            ``{"parent": <matching eero envelope>}`` when found, else ``{}``.
        """
        cache_key = self._eeros_list_cache_key(network_id)
        if not self._is_cache_valid("eeros", cache_key):
            return {}
        cached = self._get_from_cache("eeros", cache_key)
        if not isinstance(cached, dict):
            return {}
        match = self._find_by_id_or_url(cached.get("data"), eero_id)
        return {"parent": match} if match is not None else {}

    @staticmethod
    def _device_cache_key(network_id: str, device_id: str) -> str:
        """Build the cache key of one device, identical for every spelling of its id.

        Takes the last path segment of ``device_id`` (so a bare id, a path and
        an absolute URL agree). When that segment is a 12-hex-digit MAC in any
        spelling (colons, dashes, dots or none, any case) it is reduced to
        lowercase hex without separators; any other id is kept as it is. Only
        the cache key is canonicalised: requests still carry the caller's value.

        Args:
            network_id: The resolved network ID the device belongs to.
            device_id: A bare id or MAC, API-returned path, or absolute URL.

        Returns:
            The key for the ``devices`` cache section.

        Raises:
            EeroValidationException: If ``device_id`` is empty or not a string.
        """
        segment = id_from_url(device_id)
        mac = segment.translate(_MAC_SEPARATORS)
        if _MAC_HEX.fullmatch(mac):
            segment = mac.lower()
        return f"{EeroClient._bare_id(network_id)}_{segment}"

    def _device_parent_kwargs(self, network_id: str, device_id: str) -> Dict[str, Any]:
        """Build a ``parent=`` kwarg dict from a cached single-device envelope.

        Args:
            network_id: The resolved network ID the device belongs to.
            device_id: The device's bare MAC, path, or absolute URL.

        Returns:
            ``{"parent": <cached device envelope>}`` when a fresh cached
            envelope exists for this exact device, else ``{}``.
        """
        cache_key = self._device_cache_key(network_id, device_id)
        if not self._is_cache_valid("devices", cache_key):
            return {}
        cached = self._get_from_cache("devices", cache_key)
        return {"parent": cached} if cached is not None else {}

    # ==================== Authentication ====================

    def _forget_discovered_network(self) -> None:
        """Drop the preferred network when discovery chose it.

        A network chosen with :meth:`set_preferred_network` is kept. Called
        whenever the credentials may change, so calls without ``network_id``
        never keep targeting the previous account's network.
        """
        if not self._preferred_network_explicit:
            self._preferred_network_id = None

    def _reset_session_state(self) -> None:
        """Clear the cache and any discovered network after a session change."""
        self.clear_cache()
        self._forget_discovered_network()

    async def login(self, user_identifier: str) -> bool:
        """Start the login process by requesting a verification code.

        Args:
            user_identifier: Email address or phone number for the Eero account

        Returns:
            True if login request was successful

        Note:
            A successful request forgets an auto-discovered preferred network,
            since the credentials are about to change. See
            :meth:`set_preferred_network`.
        """
        result = await self._api.login(user_identifier)
        if result:
            self._forget_discovered_network()
        return result

    async def verify(self, verification_code: str) -> bool:
        """Verify login with the code sent to the user.

        Args:
            verification_code: The verification code sent to the user

        Returns:
            True if verification was successful
        """
        result = await self._api.verify(verification_code)
        if result:
            self._reset_session_state()
        return result

    async def logout(self) -> bool:
        """Log out from the Eero API.

        Returns:
            True if logout was successful
        """
        result = await self._api.logout()
        if result:
            self._reset_session_state()
        return result

    async def set_session_token(self, token: str) -> None:
        """Seed the active session with a pre-existing session token.

        Bypasses the interactive login + verify flow.  Useful when the token
        is supplied externally (e.g. from a secret manager, environment
        variable, or test fixture).

        Any in-memory cache entries are invalidated so that the very next
        request uses the new session, and an auto-discovered preferred network
        is forgotten (see :meth:`set_preferred_network`).

        Args:
            token: The opaque session-cookie value (the ``s=`` cookie).

        Raises:
            EeroValidationException: If the token is empty or non-string.
        """
        await self._api.auth.set_session_token(token)
        self._reset_session_state()

    async def clear_session_token(self) -> None:
        """Clear the active session token from cookie jar, in-memory creds, and storage.

        Any in-memory cache entries are invalidated alongside the token so that
        subsequent requests are not served stale data from a previous session.
        An auto-discovered preferred network is forgotten as well (see
        :meth:`set_preferred_network`).
        """
        await self._api.auth.clear_session_token()
        self._reset_session_state()

    async def resend_verification_code(self) -> bool:
        """Resend the verification code for a pending login.

        A :meth:`login` call must be pending. Without one there is no session
        token to resend against, and this raises, exactly as :meth:`verify`
        does.

        Returns:
            True if the code was resent, False on an API-level failure

        Raises:
            EeroAuthenticationException: If no login is pending
            EeroNetworkException: If there is a network error
        """
        return await self._api.auth.resend_verification_code()

    async def clear_auth_data(self) -> None:
        """Remove every stored credential record without contacting the API.

        Unlike :meth:`clear_session_token`, which clears the session only, and
        :meth:`logout`, which invalidates the session on the server and then
        clears it, this removes every stored credential record from every
        storage backend (keyring and file) and makes no API call. The
        preferred network, including one chosen with
        :meth:`set_preferred_network`, is reset and the cache is emptied,
        since nothing cached is attributable to a session any more.
        """
        await self._api.auth.clear_auth_data()
        self._preferred_network_id = None
        self._preferred_network_explicit = False
        self.clear_cache()

    # ==================== Account ====================

    async def get_account(self, refresh_cache: bool = False) -> Dict[str, Any]:
        """Get account information - returns raw Eero API response.

        Args:
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        if not refresh_cache and self._is_cache_valid("account"):
            cached = self._get_from_cache("account")
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.account.get_account()
        self._update_cache("account", None, response, epoch=cache_epoch)
        return response

    # ==================== Networks ====================

    async def get_networks(self, refresh_cache: bool = False) -> Dict[str, Any]:
        """Get list of networks - returns raw Eero API response.

        Args:
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Note:
            The Eero API may return an empty list from the /networks endpoint.
            In this case, we fall back to extracting networks from the /account endpoint.
            A failure of that fallback (authentication, rate limit, timeout,
            transport or API error) propagates and nothing is cached: it
            means the account could not be consulted, which is not the same
            as the account having no networks. Only a successful fallback
            that finds no networks yields a cacheable empty result.

            /networks lists only the networks the account owns. When it is
            not empty, networks the account administers through eero
            Multi-Admin (listed only on /account) are appended after the
            owned networks, de-duplicated by network id. A fresh cached
            /account response is reused rather than refetched, even when
            ``refresh_cache`` is set. If /account cannot be read in this
            path, the owned networks are returned but not cached, and any
            older cached list is dropped, so the next call tries again.
            When the listing is the nested ``{"count": N, "data": [...]}``
            container (under ``data.networks`` or ``data.data``), admin
            networks are added to its inner list and, when the container has
            a ``count`` key, ``count`` is recomputed to match the merged list.

            A listing counts as empty when it is falsy (absent, ``[]``,
            ``{}``, ``None``) or is a nested container whose ``data`` is an
            empty list. A malformed listing (a string, a number, a dict
            without a list ``data``) is returned unchanged without reading
            ``/account``; a non-empty list or container gets the admin merge
            described above. When
            the fallback finds networks for an empty nested container, the
            result keeps the container shape under its original key
            (``data.networks`` or ``data.data``), with ``count`` set to the
            number of networks only if the container had a ``count`` key;
            otherwise the result is ``{"meta": ..., "data": {"networks": [...]}}``.

        Raises:
            EeroException: If the account fallback fails, e.g.
                ``EeroAuthenticationException`` or ``EeroRateLimitException``.
        """
        if not refresh_cache and self._is_cache_valid("networks"):
            cached = self._get_from_cache("networks")
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        # The entry this read may supersede; _update_cache replaces the entry
        # object, so identity tells whether another call stored a newer one.
        superseded_entry = self._cache.get("networks")
        response = await self._api.networks.get_networks()

        # Check if response has networks
        # A non-dict response has always raised AttributeError here, before any
        # /account call; the tolerant listing helper must not change that.
        response.get("data")
        list_key, raw_networks = self._networks_listing(response)

        cacheable = True
        # If /networks returns empty, fall back to /account endpoint
        if self._listing_is_empty(raw_networks):
            _LOGGER.debug("Networks endpoint returned empty, falling back to account endpoint")
            account_response = await self.get_account(refresh_cache=True)
            networks = self._networks_from_account(account_response)
            if networks:
                # Construct a response in the expected format. An empty nested
                # container keeps its shape (and its count, if it had one)
                # under the key it came from; everything else is a plain list.
                if list_key is not None and isinstance(raw_networks, dict) and raw_networks:
                    container = {**raw_networks, "data": networks}
                    if "count" in raw_networks:
                        container["count"] = len(networks)
                    listing: Any = {list_key: container}
                else:
                    listing = {"networks": networks}
                response = {
                    "meta": response.get("meta", {}),
                    "data": listing,
                }
        else:
            # /networks lists only networks the account owns; networks it
            # administers through eero Multi-Admin appear only on /account.
            response, cacheable = await self._merge_admin_networks(response, raw_networks)

        if cacheable:
            self._update_cache("networks", None, response, epoch=cache_epoch)
        elif self._cache.get("networks") is superseded_entry:
            # This read could not consult /account, so its result may be
            # incomplete. Drop the older entry it was meant to replace (for
            # example when refresh_cache was set) so the next call retries
            # /account; an entry another call stored meanwhile is left alone.
            # Remove the entry rather than zeroing its timestamp: freshness is
            # measured against time.monotonic(), which on a recently booted
            # host can still be within the cache timeout of 0.
            self._cache.pop("networks", None)

        # Set preferred network ID if not already set
        if not self._preferred_network_id:
            # Re-extract networks from updated response
            _, raw_listing = self._networks_listing(response)
            networks = self._listing_items(raw_listing)

            if networks and isinstance(networks[0], dict):
                first_network = networks[0]
                net_id = first_network.get("id")
                if not net_id and first_network.get("url"):
                    net_id = first_network["url"].rstrip("/").split("/")[-1]
                if net_id:
                    # The API returns "id" as a JSON integer for some
                    # accounts; always coerce to str so preferred_network_id
                    # matches its declared Optional[str] type (see #137).
                    self._preferred_network_id = str(net_id)

        return response

    @staticmethod
    def _networks_listing(response: Any) -> Tuple[Optional[str], Any]:
        """Locate the network listing in a raw ``/networks``-style response.

        Mirrors the key choice the facade has always made: ``data`` itself when
        it is a list, otherwise the first truthy of ``data.networks`` and
        ``data.data``. The listing may be a list or the nested
        ``{"count": N, "data": [...]}`` container.

        Args:
            response: Raw response envelope.

        Returns:
            ``(key, raw)``: the ``data`` key the listing came from (``None``
            when ``data`` is itself the list, or nothing was found) and the
            listing as found (``[]`` when absent). Never raises.
        """
        data = response.get("data") if isinstance(response, dict) else None
        if isinstance(data, list):
            return None, data
        if isinstance(data, dict):
            for key in ("networks", "data"):
                candidate = data.get(key)
                if candidate:
                    return key, candidate
        return None, []

    @staticmethod
    def _listing_items(raw: Any) -> List[Any]:
        """Return the network items of a listing from ``_networks_listing``.

        Args:
            raw: A list, or a nested container whose ``data`` is a list.

        Returns:
            The items, or an empty list for anything else. Never raises.
        """
        if isinstance(raw, list):
            return raw
        if isinstance(raw, dict) and isinstance(raw.get("data"), list):
            return raw["data"]
        return []

    @staticmethod
    def _listing_is_empty(raw: Any) -> bool:
        """Tell whether a listing should trigger the ``/account`` fallback.

        Empty means falsy, or a nested container whose ``data`` is an empty
        list. Malformed truthy listings are not empty.
        """
        if not raw:
            return True
        return isinstance(raw, dict) and isinstance(raw.get("data"), list) and not raw["data"]

    @staticmethod
    def _networks_from_account(account_response: Dict[str, Any]) -> List[Any]:
        """Extract the network list from a raw ``/account`` envelope.

        Args:
            account_response: Raw ``/account`` response.

        Returns:
            The networks listed under ``data.networks`` (either a bare list or
            wrapped in ``{"data": [...]}``), or an empty list when absent or
            malformed.
        """
        if not isinstance(account_response, dict):
            return []
        account_data = account_response.get("data")
        networks_data = account_data.get("networks") if isinstance(account_data, dict) else None
        if isinstance(networks_data, dict):
            networks_data = networks_data.get("data")
        return networks_data if isinstance(networks_data, list) else []

    @staticmethod
    def _network_key(network: Any) -> Optional[str]:
        """Identify a network entry by its ``id``, or the last segment of its ``url``."""
        if not isinstance(network, dict):
            return None
        net_id = network.get("id")
        if net_id is None and isinstance(network.get("url"), str):
            net_id = network["url"].rstrip("/").split("/")[-1] or None
        return str(net_id) if net_id is not None else None

    async def _merge_admin_networks(
        self, response: Dict[str, Any], networks: Any
    ) -> Tuple[Dict[str, Any], bool]:
        """Append networks listed on ``/account`` but missing from ``/networks``.

        ``/networks`` returns only the networks the account owns. Networks the
        account was invited to as an admin are listed only on ``/account``, so
        without this they never appear. The owned networks keep their place at
        the front, which leaves auto-selection of the preferred network as it
        was. A fresh cached ``/account`` response is reused to stay within the
        rate limit. If ``/account`` cannot be read, the ``/networks`` result
        is returned unchanged rather than failing a read that succeeded, and
        is flagged as not cacheable because it may be missing networks.

        Args:
            response: Raw, non-empty ``/networks`` response.
            networks: The network listing extracted from ``response``: a list,
                or the nested ``{"count": N, "data": [...]}`` container.

        Returns:
            A ``(response, cacheable)`` tuple: ``response`` with any
            admin-only networks appended to its list, and whether it is
            complete enough to cache. A nested container keeps its shape; its
            ``count`` key, if present, is set to the merged length.
        """
        # data["networks"] may be the nested {"count": N, "data": [...]}
        # container (see the raw response format page of the docs); merge into its list.
        container = networks if isinstance(networks, dict) else None
        owned = container.get("data") if container is not None else networks
        if not isinstance(owned, list):
            return response, True

        try:
            account_response = await self.get_account()
        except EeroException as exc:
            _LOGGER.debug("Could not read /account to find admin networks: %s", exc)
            return response, False

        seen = {key for key in map(self._network_key, owned) if key is not None}
        extra = []
        for network in self._networks_from_account(account_response):
            key = self._network_key(network)
            if key is None or key in seen:
                continue
            seen.add(key)
            extra.append(network)
        if not extra:
            return response, True

        merged = owned + extra
        if container is None:
            listing: Any = merged
        else:
            listing = {**container, "data": merged}
            if "count" in container:
                listing["count"] = len(merged)
        data = response.get("data")
        if isinstance(data, dict):
            # Write back under the key the listing was read from.
            list_key, _ = self._networks_listing(response)
            return {**response, "data": {**data, list_key or "data": listing}}, True
        return {**response, "data": listing}, True

    async def get_network(
        self, network_id: Optional[str] = None, refresh_cache: bool = False
    ) -> Dict[str, Any]:
        """Get network information - returns raw Eero API response.

        Args:
            network_id: ID of the network to get (uses preferred network if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)
        cache_key = self._network_cache_key(network_id)

        if not refresh_cache and self._is_cache_valid("network", cache_key):
            cached = self._get_from_cache("network", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.networks.get_network(network_id)
        self._update_cache("network", cache_key, response, epoch=cache_epoch)
        return response

    async def get_premium_status(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get premium status - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.networks.get_premium_status(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_network_name(self, name: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Set network name - returns raw Eero API response.

        Args:
            name: The new network name.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroValidationException: If name is not a non-empty string
        """
        require_non_empty_string("name", name)
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.set_network_name(
            network_id, name, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_hide_5g(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Temporarily hide (or un-hide) the network's 5 GHz band.

        Returns the raw API response. The flag is reported in the network
        envelope's ``temporary_flags``, so the cached network entry is
        dropped after a successful write.

        .. warning::
            Hiding 5 GHz disconnects 5 GHz clients while it takes effect,
            and this write has not been confirmed against a live network.
            Read the current flag first and skip the write if it is
            unchanged, and never retry a failed write in a loop.

        Args:
            enabled: ``True`` to hide 5 GHz, ``False`` to clear the flag.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroValidationException: If enabled is not a bool
        """
        require_bool("enabled", enabled)
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.set_hide_5g(network_id, enabled)
        self._invalidate_network_cache(network_id)
        return response

    async def set_network_password(
        self, password: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the network's Wi-Fi password - returns raw Eero API response.

        .. warning::
            This write disconnects clients while it takes effect, and has
            not been confirmed against a live network. Follow the
            read-compare-skip discipline and do not retry on failure.
        """
        require_non_empty_string("password", password)
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.set_network_password(
            network_id, password, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def clear_network_password(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Clear the network's Wi-Fi password - returns raw Eero API response.

        .. warning::
            This write disconnects clients while it takes effect, and has
            not been confirmed against a live network. Follow the
            read-compare-skip discipline and do not retry on failure.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.clear_network_password(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Eeros ====================

    async def get_eeros(
        self, network_id: Optional[str] = None, refresh_cache: bool = False
    ) -> Dict[str, Any]:
        """Get list of Eero devices - returns raw Eero API response.

        Args:
            network_id: ID of the network to get Eeros from (uses preferred if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": [...]}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)

        cache_key = self._eeros_list_cache_key(network_id)
        if not refresh_cache and self._is_cache_valid("eeros", cache_key):
            cached = self._get_from_cache("eeros", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.eeros.get_eeros(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._update_cache("eeros", cache_key, response, epoch=cache_epoch)
        return response

    async def get_eero(
        self,
        eero_id: str,
        network_id: Optional[str] = None,
        refresh_cache: bool = False,
    ) -> Dict[str, Any]:
        """Get information about a specific Eero device - returns raw Eero API response.

        Args:
            eero_id: ID of the Eero device to get
            network_id: ID of the network (uses preferred if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)
        return await self._api.eeros.get_eero(
            network_id, eero_id, **self._eero_parent_kwargs(network_id, eero_id)
        )

    async def reboot_eero(self, eero_id: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Reboot an Eero device - returns raw Eero API response.

        Args:
            eero_id: ID of the Eero device to reboot
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.eeros.reboot_eero(
            network_id, eero_id, **self._eero_parent_kwargs(network_id, eero_id)
        )
        self._invalidate_eeros_cache(network_id)
        return response

    def _invalidate_eeros_cache(self, network_id: str) -> None:
        """Drop the cached eeros list for a network after a write to one of its eeros."""
        self._cache_epoch += 1
        cache_key = self._eeros_list_cache_key(network_id)
        if cache_key in self._cache.get("eeros", {}):
            del self._cache["eeros"][cache_key]

    async def set_location(
        self, eero_id: str, location: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the descriptive location label for an Eero device - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network. Follow
            the read-compare-skip discipline: read `get_eero` first, and
            only issue this write when the stored location differs from the
            desired one.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.set_location(
            network_id, eero_id, location, **self._eero_parent_kwargs(network_id, eero_id)
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def get_connections(
        self, eero_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get an Eero device's client connections - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.eeros.get_connections(
            network_id, eero_id, **self._eero_parent_kwargs(network_id, eero_id)
        )

    # ==================== Devices ====================

    async def get_devices(
        self,
        network_id: Optional[str] = None,
        refresh_cache: bool = False,
        *,
        thread: Optional[bool] = None,
        proxied_node: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Get list of connected devices - returns raw Eero API response.

        Args:
            network_id: ID of the network to get devices from (uses preferred if None)
            refresh_cache: Whether to refresh the cache
            thread: When supplied, filters devices by Thread membership.
                Bypasses the cache, since the cached list is unfiltered.
            proxied_node: When supplied, filters devices by whether they are
                a proxied node. Bypasses the cache, like ``thread``.

        Returns:
            Raw API response: {"meta": {...}, "data": [...]}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)
        filtered = thread is not None or proxied_node is not None

        cache_key = self._devices_list_cache_key(network_id)
        if not filtered and not refresh_cache and self._is_cache_valid("devices", cache_key):
            cached = self._get_from_cache("devices", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.devices.get_devices(
            network_id,
            thread=thread,
            proxied_node=proxied_node,
            **self._network_parent_kwargs(network_id),
        )
        if not filtered:
            self._update_cache("devices", cache_key, response, epoch=cache_epoch)
        return response

    async def get_device(
        self,
        device_id: str,
        network_id: Optional[str] = None,
        refresh_cache: bool = False,
    ) -> Dict[str, Any]:
        """Get information about a specific device - returns raw Eero API response.

        Args:
            device_id: ID of the device to get
            network_id: ID of the network (uses preferred if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)

        cache_key = self._device_cache_key(network_id, device_id)
        if not refresh_cache and self._is_cache_valid("devices", cache_key):
            cached = self._get_from_cache("devices", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.devices.get_device(network_id, device_id)
        self._update_cache("devices", cache_key, response, epoch=cache_epoch)
        return response

    async def set_device_nickname(
        self, device_id: str, nickname: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set a nickname for a device - returns raw Eero API response.

        Args:
            device_id: ID of the device
            nickname: New nickname for the device
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.devices.set_device_nickname(network_id, device_id, nickname)

        # Clear device cache
        self._invalidate_device_cache(network_id, device_id)

        return response

    async def block_device(
        self, device_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add a device to the network's block list - returns raw Eero API response.

        Args:
            device_id: MAC address of the device to block.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.devices.block_device(network_id, device_id)

        self._invalidate_device_cache(network_id, device_id)

        return response

    async def unblock_device(
        self, device_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Remove a device from the network's block list - returns raw Eero API response.

        Args:
            device_id: MAC address (or blacklist device ID) to unblock.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.devices.unblock_device(network_id, device_id)

        self._invalidate_device_cache(network_id, device_id)

        return response

    async def pause_device(
        self, device_id: str, paused: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Pause or unpause internet access for a device - returns raw Eero API response.

        Args:
            device_id: ID of the device
            paused: True to pause internet access, False to resume
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.devices.pause_device(network_id, device_id, paused)

        # Clear device cache
        self._invalidate_device_cache(network_id, device_id)

        return response

    async def update_device_via_link(
        self,
        device_id: str,
        *,
        nickname: Optional[str] = None,
        paused: Optional[bool] = None,
        profile: Optional[str] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update a device via its own URL - returns raw Eero API response.

        .. warning::
            Unlike `set_device_nickname`/`pause_device`, this path has not
            been live-verified. Prefer `set_device_nickname` and
            `pause_device` for those two fields. Follow the
            read-compare-skip discipline for any write through this method:
            read the device back afterwards and do not retry on failure.
        """
        network_id = await self._ensure_network_id(network_id)
        response = await self._api.devices.update_device_via_link(
            network_id,
            device_id,
            nickname=nickname,
            paused=paused,
            profile=profile,
            **self._device_parent_kwargs(network_id, device_id),
        )
        self._invalidate_device_cache(network_id, device_id)
        if profile is not None:
            # A device's profile assignment changed. The destination profile
            # and the profile the device left both report a different
            # membership now, and the previous profile is not known here, so
            # every cached profile of this network is dropped.
            self._invalidate_all_profile_caches(network_id)
        return response

    async def set_device_type(
        self, device_id: str, device_type: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set a device's type - returns raw Eero API response.

        Live-verified on 2026-09-20: this write's value persisted and read
        back correctly, and the response echoes the new type.
        """
        network_id = await self._ensure_network_id(network_id)
        response = await self._api.devices.set_device_type(network_id, device_id, device_type)
        self._invalidate_device_cache(network_id, device_id)
        return response

    async def get_device_labels(
        self, device_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get the hardware/manufacturer labels for a device - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id)
        return await self._api.devices.get_device_labels(network_id, device_id)

    async def set_device_labels(
        self,
        device_id: str,
        *,
        make_label: Optional[str] = None,
        model_label: Optional[str] = None,
        version_label: Optional[str] = None,
        type_label: Optional[str] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set the hardware/manufacturer labels for a device - returns raw Eero API response.

        .. warning::
            Verified NO-OP as of 2026-09-20: the PUT returns HTTP 200 with
            all four label keys echoed back in the response envelope, but
            the read-back (`get_device_labels`) never shows the new value.
            Do not rely on this method to change a device's labels.
        """
        network_id = await self._ensure_network_id(network_id)
        response = await self._api.devices.set_device_labels(
            network_id,
            device_id,
            make_label=make_label,
            model_label=model_label,
            version_label=version_label,
            type_label=type_label,
        )
        self._invalidate_device_cache(network_id, device_id)
        return response

    def _invalidate_device_cache(self, network_id: str, *device_ids: str) -> None:
        """Invalidate the cached entries of devices and the network's device list.

        Args:
            network_id: The resolved network ID the devices belong to.
            *device_ids: Devices to drop, each as a bare id or MAC, path, or
                absolute URL in any spelling :meth:`_device_cache_key` accepts.
        """
        self._cache_epoch += 1
        devices = self._cache.get("devices", {})
        for device_id in device_ids:
            devices.pop(self._device_cache_key(network_id, device_id), None)
        devices.pop(self._devices_list_cache_key(network_id), None)

    # ==================== Profiles ====================

    async def get_profiles(
        self, network_id: Optional[str] = None, refresh_cache: bool = False
    ) -> Dict[str, Any]:
        """Get list of profiles - returns raw Eero API response.

        Args:
            network_id: ID of the network to get profiles from (uses preferred if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": [...]}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)

        cache_key = self._profiles_list_cache_key(network_id)
        if not refresh_cache and self._is_cache_valid("profiles", cache_key):
            cached = self._get_from_cache("profiles", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.profiles.get_profiles(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._update_cache("profiles", cache_key, response, epoch=cache_epoch)
        return response

    async def get_profile(
        self,
        profile_id: str,
        network_id: Optional[str] = None,
        refresh_cache: bool = False,
    ) -> Dict[str, Any]:
        """Get information about a specific profile - returns raw Eero API response.

        Args:
            profile_id: ID of the profile to get
            network_id: ID of the network (uses preferred if None)
            refresh_cache: Whether to refresh the cache

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id)

        cache_key = self._profile_cache_key(network_id, profile_id)
        if not refresh_cache and self._is_cache_valid("profiles", cache_key):
            cached = self._get_from_cache("profiles", cache_key)
            if cached:
                return cached

        cache_epoch = self._cache_epoch
        response = await self._api.profiles.get_profile(network_id, profile_id)
        self._update_cache("profiles", cache_key, response, epoch=cache_epoch)
        return response

    async def pause_profile(
        self, profile_id: str, paused: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Pause or unpause internet access for a profile - returns raw Eero API response.

        Args:
            profile_id: ID of the profile
            paused: Whether to pause or unpause the profile
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.profiles.pause_profile(network_id, profile_id, paused)

        # Clear profile cache
        self._invalidate_profile_cache(network_id, profile_id)

        return response

    @staticmethod
    def _bare_id(value: Any) -> str:
        """Reduce a bare id, path or absolute URL to its trailing segment.

        Unlike `id_from_url` this never raises: it runs in ``finally`` blocks,
        where an exception would mask the original one.
        """
        if isinstance(value, str) and value:
            return id_from_url(value)
        return str(value)

    def _network_cache_key(self, network_id: str) -> str:
        """Key the network snapshot by its bare id.

        A bare id, an API path and an absolute URL share one entry, so a write
        that names the network in any spelling evicts the entry a read cached.
        """
        return self._bare_id(network_id)

    def _eeros_list_cache_key(self, network_id: str) -> str:
        """Key a network's eeros list by its bare network id."""
        return f"{self._bare_id(network_id)}_eeros"

    def _devices_list_cache_key(self, network_id: str) -> str:
        """Key a network's devices list by its bare network id."""
        return f"{self._bare_id(network_id)}_devices"

    def _profile_cache_key(self, network_id: str, profile_id: str) -> str:
        """Key a single profile by bare network and profile ids.

        A caller may pass a bare id, an API path or an absolute URL; all
        three share one entry, so a write that knows only the bare ids (such
        as a schedule write) evicts whichever form was read.
        """
        return f"{self._bare_id(network_id)}_{self._bare_id(profile_id)}"

    def _profiles_list_cache_key(self, network_id: str) -> str:
        """Key a network's profiles list by its bare network id."""
        return f"{self._bare_id(network_id)}_profiles"

    def _invalidate_profile_cache(self, network_id: str, profile_id: str) -> None:
        """Invalidate profile-related cache entries."""
        self._cache_epoch += 1
        profiles = self._cache.get("profiles", {})
        profiles.pop(self._profile_cache_key(network_id, profile_id), None)
        profiles.pop(self._profiles_list_cache_key(network_id), None)

    def _invalidate_profiles_list_cache(self, network_id: str) -> None:
        """Invalidate the profiles list cache for a network."""
        self._cache_epoch += 1
        self._cache.get("profiles", {}).pop(self._profiles_list_cache_key(network_id), None)

    def _invalidate_all_profile_caches(self, network_id: str) -> None:
        """Invalidate every cached profile of a network, and its profiles list.

        Used when a membership change touches a profile the caller did not
        name (a device moving between profiles leaves the previous profile
        unknown), so no single-profile entry of that network can be trusted.
        """
        self._cache_epoch += 1
        prefix = f"{self._bare_id(network_id)}_"
        profiles = self._cache.get("profiles", {})
        for cache_key in [key for key in profiles if key.startswith(prefix)]:
            del profiles[cache_key]

    async def create_profile(
        self,
        name: str,
        *,
        devices: Optional[List[str]] = None,
        paused: Optional[bool] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a new profile on the network - returns raw Eero API response.

        Live-verified 2026-12-03 (read-back, no node reboot).

        Args:
            name: Name for the new profile
            devices: Optional list of device URLs to assign at creation time.
            paused: Optional initial paused state.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.profiles.create_profile(
            network_id,
            name,
            devices=devices,
            paused=paused,
            **self._network_parent_kwargs(network_id),
        )

        self._invalidate_profiles_list_cache(network_id)

        return response

    async def rename_profile(
        self, profile_id: str, name: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Rename an existing profile - returns raw Eero API response.

        Args:
            profile_id: ID of the profile to rename
            name: New name for the profile
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.profiles.rename_profile(network_id, profile_id, name)

        self._invalidate_profile_cache(network_id, profile_id)
        self._invalidate_profiles_list_cache(network_id)

        return response

    async def delete_profile(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete a profile from the network - returns raw Eero API response.

        Devices previously assigned to this profile will become unassigned.
        Live-verified 2026-12-03 on a throwaway profile (read-back, no node
        reboot).

        Args:
            profile_id: ID of the profile to delete
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {"code": 200, ...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.profiles.delete_profile(network_id, profile_id)

        self._invalidate_profile_cache(network_id, profile_id)
        self._invalidate_profiles_list_cache(network_id)

        return response

    # ==================== Guest Network ====================

    async def get_guest_network(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get guest network configuration - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.networks.get_guest_network(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_guest_network(
        self,
        enabled: bool,
        name: Optional[str] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enable or disable the guest network - returns raw Eero API response.

        Use `set_guest_password` to set the guest network's password.

        Args:
            enabled: Whether to enable or disable the guest network
            name: Optional new name for the guest network
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroValidationException: If enabled is not a bool, or name is
                supplied but is not a non-empty string
        """
        require_bool("enabled", enabled)
        if name is not None:
            require_non_empty_string("name", name)
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.networks.set_guest_network(
            network_id,
            enabled=enabled,
            name=name,
            **self._network_parent_kwargs(network_id),
        )

        # Clear network cache
        self._invalidate_network_cache(network_id)

        return response

    async def set_guest_password(
        self, password: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the guest network's password - returns raw Eero API response.

        Live-verified on 2026-09-20: the new password read back correctly.
        This write disconnects guest clients while it takes effect -- never
        retry a failed write in a loop.
        """
        require_non_empty_string("password", password)
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.set_guest_password(network_id, password)
        self._invalidate_network_cache(network_id)
        return response

    async def clear_guest_password(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Clear the guest network's password - returns raw Eero API response.

        Live-verified on 2026-09-20: clearing and restoring the guest
        password both read back correctly. This write disconnects guest
        clients while it takes effect -- never retry a failed write in a
        loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.clear_guest_password(network_id)
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Speed Test ====================

    async def run_speed_test(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Run a speed test on the network - returns raw Eero API response.

        Args:
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)

        response = await self._api.networks.run_speed_test(
            network_id, **self._network_parent_kwargs(network_id)
        )

        # Clear network cache
        self._invalidate_network_cache(network_id)

        return response

    async def reboot_network(
        self,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Reboot the entire network - returns raw Eero API response.

        .. warning::
            Every eero on the network restarts and all clients lose
            connectivity for minutes. A 200 means the request was accepted,
            not that the network has settled: the reboot lands later. Check
            before calling, and never wrap this in a retry loop.

        Invalidates the cached network, eeros and devices.

        Args:
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.networks.reboot_network(
            network_id, **self._network_parent_kwargs_or(network_id, parent)
        )
        self._invalidate_network_cache(network_id)
        self._invalidate_eeros_cache(network_id)
        self._invalidate_device_cache(network_id)
        return response

    async def get_speed_tests(
        self,
        network_id: Optional[str] = None,
        *,
        limit: Optional[int] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get past speed test results - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.networks.get_speed_tests(
            network_id,
            limit=limit,
            start_time=start_time,
            end_time=end_time,
            **self._network_parent_kwargs(network_id),
        )

    async def create_burst_reporter(
        self,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Request a live-usage burst for the network - returns raw Eero API response.

        POSTs the ``""`` body to the network's ``burst_reporters`` link. The
        response carries ``data.next_burst`` (a timestamp string). About 12
        seconds later the device list's ``usage.down_mbps`` and
        ``usage.up_mbps`` carry fresh values; before the POST they are zero or
        stale. This does not run a speed test and changes no setting. At most
        one burst may be requested per minute per network.

        To read a network-wide throughput figure: request a burst, wait roughly
        12 seconds, read the devices with ``get_devices(refresh_cache=True)``
        and sum ``usage.down_mbps`` / ``usage.up_mbps`` across the devices
        where ``connected`` is true.

        Invalidates the cached device list, so a caller that polls faster than
        the 60 s cache TTL should still pass ``refresh_cache=True`` on the
        follow-up :meth:`get_devices`.

        .. note::
            Live-verified 2026-10-20: the usage values refreshed within 12
            seconds and had largely decayed again by 30 seconds, no WAN-level
            usage field appeared on the network envelope, and no node
            rebooted. Read the device list about 12 seconds after the POST,
            not later. Never retry it in a loop.

        Args:
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {"next_burst": "..."}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.burst_reporters.create_burst_reporter(
            network_id, **self._network_parent_kwargs_or(network_id, parent)
        )
        self._invalidate_device_cache(network_id)
        return response

    # ==================== Network Settings ====================

    def set_preferred_network(self, network_id: Union[str, int]) -> None:
        """Set the preferred network ID to use for requests.

        This is an in-memory preference only. For persistent storage,
        the CLI application should manage its own configuration file.

        The choice is explicit and survives session changes. A network found
        by auto-discovery is not: it is forgotten on :meth:`login`,
        :meth:`verify`, :meth:`logout`, :meth:`set_session_token` and
        :meth:`clear_session_token`, so the next call without ``network_id``
        discovers the network of the new credentials. Call this again after a
        session change only if you want a different network than the one
        already chosen.

        Args:
            network_id: ID of the network to use. Accepted as ``str`` or
                ``int`` since the Eero API returns network ids as a JSON
                integer for some accounts (see issue #137); always stored
                as ``str`` to match :attr:`preferred_network_id`'s declared
                type.
        """
        self._preferred_network_id = str(network_id)
        self._preferred_network_explicit = True

    @property
    def preferred_network_id(self) -> Optional[str]:
        """Get the preferred network ID."""
        return self._preferred_network_id

    # ==================== Diagnostics & Settings ====================

    async def get_diagnostics(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network diagnostics - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.diagnostics.get_diagnostics(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def run_diagnostics(
        self,
        network_id: Optional[str] = None,
        *,
        device: Optional[str] = None,
        symptom: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Run network diagnostics - returns raw Eero API response.

        .. warning::
            The request body shape has not been confirmed against a live
            network. Follow the read-compare-skip discipline where
            applicable, and do not retry on failure.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.diagnostics.run_diagnostics(
            network_id,
            device=device,
            symptom=symptom,
            **self._network_parent_kwargs(network_id),
        )

    async def get_insights(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        insight_type: str,
        cadence: str = "daily",
    ) -> Dict[str, Any]:
        """Query insights time-series data - returns raw Eero API response.

        Thin wrapper over :meth:`InsightsAPI.get_insights`. See that method's
        docstring for parameter semantics and response shape. The Eero cloud
        API requires ``start``, ``end``, ``insight_type``, and ``cadence``
        as query parameters; only ``cadence`` has an SDK-supplied default
        (``"daily"``) since it controls display bucketing rather than data
        scope.

        Args:
            network_id: ID of the network (uses preferred if None).
            start: Window start, ISO 8601 timestamp (e.g. ``"2026-07-21T00:00:00Z"``).
            end: Window end, ISO 8601 timestamp.
            insight_type: One of ``"adblock"``, ``"blocked"``, ``"inspected"``.
            cadence: One of ``"hourly"``, ``"daily"``, ``"weekly"``. Defaults to
                ``"daily"``.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_insights(
            network_id,
            start=start,
            end=end,
            insight_type=insight_type,
            cadence=cadence,
        )

    async def get_devices_insights(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """Query insights series for every device on a network - raw response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_devices_insights(
            network_id,
            start=start,
            end=end,
            cadence=cadence,
            insight_type=insight_type,
            **self._network_parent_kwargs(network_id),
        )

    async def get_device_insights(
        self,
        device_id: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """Query the insights series for a single device - raw response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_device_insights(
            network_id,
            device_id,
            start=start,
            end=end,
            cadence=cadence,
            insight_type=insight_type,
        )

    async def get_profiles_insights(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """Query insights series for every profile on a network - raw response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_profiles_insights(
            network_id,
            start=start,
            end=end,
            cadence=cadence,
            insight_type=insight_type,
            **self._network_parent_kwargs(network_id),
        )

    async def get_profile_insights(
        self,
        profile_id: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """Query the insights series for a single profile - raw response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_profile_insights(
            network_id,
            profile_id,
            start=start,
            end=end,
            cadence=cadence,
            insight_type=insight_type,
        )

    async def get_profile_devices_insights(
        self,
        profile_id: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        insight_type: str,
    ) -> Dict[str, Any]:
        """Query insights series for the devices assigned to a profile - raw response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.insights.get_profile_devices_insights(
            network_id,
            profile_id,
            start=start,
            end=end,
            cadence=cadence,
            insight_type=insight_type,
        )

    async def get_routing(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get network routing - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.routing.get_routing(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def get_thread(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get Thread status - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.thread.get_thread(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_thread_enabled(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable or disable Thread - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network. Follow
            the read-compare-skip discipline: read `get_thread` first, and
            only issue this write when the stored value differs from the
            desired one.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.thread.set_thread_enabled(network_id, enabled)
        self._invalidate_network_cache(network_id)
        return response

    async def update_thread(
        self,
        *,
        thread_enable: Optional[bool] = None,
        enable_credential_syncing: Optional[bool] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update Thread configuration - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network. Follow
            the read-compare-skip discipline: read `get_thread` first, and
            only issue this write when the stored configuration differs from
            the desired one.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.thread.update_thread(
            network_id,
            thread_enable=thread_enable,
            enable_credential_syncing=enable_credential_syncing,
        )
        self._invalidate_network_cache(network_id)
        return response

    async def regenerate_thread_credentials(
        self, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Regenerate Thread network credentials - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network. The
            response is documented to carry a ``network`` key of unknown
            shape -- this method returns it unmodified.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.thread.regenerate_thread_credentials(network_id)
        self._invalidate_network_cache(network_id)
        return response

    async def get_support(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get support info - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.support.get_support(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def request_support(
        self,
        request_data: Dict[str, Any],
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Request support for the network - returns raw Eero API response.

        ``request_data`` is forwarded unchanged. Its fields are not documented
        by the observed spec, so the caller owns validation.

        .. warning::
            This write has not been confirmed against a live network. Never
            retry it in a loop.

        Args:
            request_data: The support request body, sent as given.
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.support.request_support(
            network_id, request_data, **self._network_parent_kwargs_or(network_id, parent)
        )

    async def get_blacklist(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get device blacklist - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.blacklist.get_blacklist(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def add_to_blacklist(
        self,
        mac: str,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Add a MAC address to the network's block list - returns raw Eero API response.

        :meth:`block_device` is the device-centric alias that delegates to the
        same operation; this is the direct form for a caller that holds a MAC
        but no device record. Live-verified (#140). Both remain.

        Args:
            mac: MAC address to block, colon-separated (``"aa:bb:cc:11:22:33"``).
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.blacklist.add_to_blacklist(
            network_id, mac, **self._network_parent_kwargs_or(network_id, parent)
        )
        # There is no blacklist cache; the device's own entry and the device
        # list are what carry the blocked state.
        self._invalidate_device_cache(network_id, mac)
        return response

    async def remove_from_blacklist(
        self,
        mac_or_device_id: str,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Remove a device from the network's block list - returns raw Eero API response.

        Live-verified (#109). Accepts a raw MAC or the colon-stripped id the
        block list reports. :meth:`unblock_device` is the device-centric alias.

        Args:
            mac_or_device_id: MAC address, or the block list's device id.
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.blacklist.remove_from_blacklist(
            network_id, mac_or_device_id, **self._network_parent_kwargs_or(network_id, parent)
        )
        self._invalidate_device_cache(network_id, mac_or_device_id)
        return response

    async def get_reservations(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get DHCP reservations - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.reservations.get_reservations(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def create_reservation(
        self, reservation_data: Dict[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a DHCP reservation - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.reservations.create_reservation(
            network_id, reservation_data, **self._network_parent_kwargs(network_id)
        )

    async def update_reservation(
        self,
        reservation_id: str,
        reservation_data: Dict[str, Any],
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update a DHCP reservation - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.reservations.update_reservation(
            reservation_id, reservation_data, network=network_id
        )

    async def delete_reservation(
        self,
        reservation_id: str,
        network_id: Optional[str] = None,
        *,
        delete_forwards: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Delete a DHCP reservation - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        kwargs: Dict[str, Any] = {}
        if delete_forwards is not None:
            kwargs["delete_forwards"] = delete_forwards
        return await self._api.reservations.delete_reservation(network_id, reservation_id, **kwargs)

    async def get_forwards(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get port forwards - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.forwards.get_forwards(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def create_forward(
        self, forward_data: Dict[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a port forward - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.forwards.create_forward(
            network_id, forward_data, **self._network_parent_kwargs(network_id)
        )

    async def update_forward(
        self,
        forward_id: str,
        forward_data: Dict[str, Any],
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update a port forward - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.forwards.update_forward(forward_id, forward_data, network=network_id)

    async def delete_forward(
        self, forward_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete a port forward - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.forwards.delete_forward(network_id, forward_id)

    async def get_transfer_stats(
        self, network_id: Optional[str] = None, device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get transfer statistics - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.transfer.get_transfer_stats(
            network_id, device_id, **self._network_parent_kwargs(network_id)
        )

    async def get_data_usage(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get network-level data usage - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_data_usage`. The reads in
        this family are time-windowed, so they are never cached.

        Args:
            network_id: ID of the network (uses preferred if None).
            start: Window start, ISO 8601 timestamp.
            end: Window end, ISO 8601 timestamp.
            cadence: Bucket size for the returned series, ``"daily"`` or
                ``"hourly"``.
            timezone: Optional IANA timezone name.
            timeout: Optional per-call ``aiohttp.ClientTimeout`` replacing the
                transport default (total 30 s, 10 s socket read) for this
                request only. All nine time-windowed data-usage reads accept it;
                ``get_data_usage_report_settings`` does not.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_data_usage(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_data_usage_breakdown(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: Optional[str] = None,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get a data usage breakdown - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_breakdown`. Not cached; the
        read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_breakdown(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_devices_data_usage(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: Optional[str] = None,
        timezone: Optional[str] = None,
        profile_id: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get per-device data usage - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_devices_usage`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_devices_usage(
            network_id,
            start=start,
            end=end,
            cadence=cadence,
            timezone=timezone,
            profile_id=profile_id,
            timeout=timeout,
        )

    async def get_device_data_usage(
        self,
        device_mac: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get data usage for a single device - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_device_usage`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_device_usage(
            network_id,
            device_mac,
            start=start,
            end=end,
            cadence=cadence,
            timezone=timezone,
            timeout=timeout,
        )

    async def get_eeros_data_usage(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get data usage for every Eero device - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_eeros_usage`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_eeros_usage(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_eeros_data_usage_summary(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get a summary of data usage across all Eero devices - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_eeros_summary`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_eeros_summary(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_eero_data_usage(
        self,
        eero_id: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get data usage for a single Eero device - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_eero_usage`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_eero_usage(
            network_id,
            eero_id,
            start=start,
            end=end,
            cadence=cadence,
            timezone=timezone,
            timeout=timeout,
        )

    async def get_profile_data_usage(
        self,
        profile_id: str,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get data usage for a single profile - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_profile_usage`. Not cached;
        the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_profile_usage(
            network_id,
            profile_id,
            start=start,
            end=end,
            cadence=cadence,
            timezone=timezone,
            timeout=timeout,
        )

    async def get_unprofiled_devices_data_usage(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: Optional[str] = None,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get data usage for devices not assigned to a profile - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_unprofiled_devices`. Not
        cached; the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_unprofiled_devices(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_unprofiled_data_usage_summary(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        cadence: str,
        timezone: Optional[str] = None,
        timeout: Optional[ClientTimeout] = None,
    ) -> Dict[str, Any]:
        """Get a summary of data usage for unprofiled devices - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_unprofiled_summary`. Not
        cached; the read is time-windowed.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_unprofiled_summary(
            network_id, start=start, end=end, cadence=cadence, timezone=timezone, timeout=timeout
        )

    async def get_data_usage_report_settings(
        self, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get the data usage report settings for a network - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.get_report_settings`.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.data_usage.get_report_settings(network_id)

    async def set_data_usage_report_settings(
        self,
        *,
        cadence: str,
        notification_day: str,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set the data usage report settings for a network - returns raw Eero API response.

        Thin wrapper over :meth:`DataUsageAPI.set_report_settings`. See that
        method's docstring — this write is not live-verified and must be
        issued conditionally (read via `get_data_usage_report_settings`
        first, skip if unchanged) rather than unconditionally or in a retry
        loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.data_usage.set_report_settings(
            network_id, cadence=cadence, notification_day=notification_day
        )
        self._invalidate_network_cache(network_id)
        return response

    async def get_ac_compat(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get AC compatibility - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.ac_compat.get_ac_compat(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def get_ouicheck(
        self,
        network_id: Optional[str] = None,
        *,
        serial: str,
        version: str,
    ) -> Dict[str, Any]:
        """Get OUI check - returns raw Eero API response.

        Args:
            network_id: ID of the network (uses preferred if None).
            serial: Serial number of the eero hardware being checked.
            version: Firmware/hardware version string of the eero hardware
                being checked.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.ouicheck.get_ouicheck(
            network_id, serial=serial, version=version, **self._network_parent_kwargs(network_id)
        )

    async def get_updates(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get update info - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.updates.get_updates(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def apply_update(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Apply a pending update - returns raw Eero API response.

        .. warning::
            This is a reboot-class write: applying an update reboots every
            node on the network, and its request/response shape has not
            been confirmed against a live network. Follow the
            read-compare-skip discipline: read `get_updates` first, and only
            issue this write when an update is actually pending. Never
            retry on failure.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.updates.apply_update(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_preferred_update_hour(
        self, hour: int, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the hour of day the network applies firmware updates.

        Returns the raw API response. The current value is readable from the
        network envelope's ``updates.preferred_update_hour``, so the cached
        network entry is dropped after a successful write.

        .. warning::
            This write has not been confirmed against a live network. Read
            the current value first and skip the write if it is unchanged,
            and never retry a failed write in a loop.

        Args:
            hour: Hour of day in the network's timezone, ``0`` (midnight to
                1am) through ``23`` (11pm to midnight).
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroValidationException: If hour is not an int from 0 to 23
        """
        require_hour("hour", hour)
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.updates.set_preferred_update_hour(network_id, hour)
        self._invalidate_network_cache(network_id)
        return response

    # ==================== LED & Nightlight ====================

    async def get_led_status(
        self, eero_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get LED status - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.eeros.get_led_status(
            network_id, eero_id, **self._eero_parent_kwargs(network_id, eero_id)
        )

    async def set_led(
        self, eero_id: str, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set LED on/off - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.set_led(
            network_id, eero_id, enabled, **self._eero_parent_kwargs(network_id, eero_id)
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def set_led_brightness(
        self, eero_id: str, brightness: int, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set LED brightness - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.set_led_brightness(
            network_id, eero_id, brightness, **self._eero_parent_kwargs(network_id, eero_id)
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def get_nightlight(
        self, eero_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get nightlight settings - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.eeros.get_nightlight(
            network_id, eero_id, **self._eero_parent_kwargs(network_id, eero_id)
        )

    async def set_nightlight(
        self,
        eero_id: str,
        enabled: Optional[bool] = None,
        brightness_percentage: Optional[int] = None,
        schedule: Optional[Dict[str, Any]] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set nightlight settings - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network.
            Follow the read-compare-skip discipline: read `get_nightlight`
            first, and only issue this write when the stored settings
            differ from the desired ones.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.set_nightlight(
            network_id,
            eero_id,
            enabled=enabled,
            brightness_percentage=brightness_percentage,
            schedule=schedule,
            **self._eero_parent_kwargs(network_id, eero_id),
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def set_nightlight_brightness(
        self,
        eero_id: str,
        brightness_percentage: int,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set nightlight brightness - returns raw Eero API response.

        Convenience wrapper around `set_nightlight` for just the brightness
        field.
        """
        return await self.set_nightlight(
            eero_id, brightness_percentage=brightness_percentage, network_id=network_id
        )

    async def set_nightlight_schedule(
        self,
        eero_id: str,
        schedule: Dict[str, Any],
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set nightlight schedule - returns raw Eero API response.

        Convenience wrapper around `set_nightlight` for just the schedule
        field.
        """
        return await self.set_nightlight(eero_id, schedule=schedule, network_id=network_id)

    # ==================== Backup Internet ====================

    async def get_backup_internet(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get backup internet configuration - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup.get_backup_internet(network_id)

    async def set_backup_internet(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable or disable backup internet - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network. Follow
            the read-compare-skip discipline: read `get_backup_internet`
            first, and only issue this write when the stored value differs
            from the desired one.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.backup.set_backup_internet(network_id, enabled)
        self._invalidate_network_cache(network_id)
        return response

    async def get_cellular_backup_usage(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get cellular backup data usage - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup.get_cellular_backup_usage(network_id)

    async def get_cellular_backup_events(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get cellular backup events - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup.get_cellular_backup_events(network_id)

    # ==================== Schedule ====================

    async def get_schedules(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get the scheduled pauses for a profile.

        Derived from the profile resource: the schedules collection GET
        returns 404 (live-verified 2026-12-01), so this returns
        ``{"meta": ..., "data": <the profile's "schedule" list>}``. Each
        element has ``url``, ``name``, ``enabled``, ``days``, ``start`` and
        ``end`` and no ``id``.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.schedule.get_schedules(network_id, profile_id)

    async def create_schedule(
        self,
        profile_id: str,
        *,
        name: str,
        days: List[str],
        start: str,
        end: str,
        enabled: bool = True,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a scheduled pause for a profile - returns raw Eero API response.

        Day names may be given in any case; the capitalised form the API
        requires is sent. The response is the full PROFILE envelope, not the
        new pause. Live-verified 2026-12-01 (capitalised days; lowercase is
        refused with 400). Do not retry a failed write in a loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        try:
            return await self._api.schedule.create_schedule(
                network_id, profile_id, name=name, days=days, start=start, end=end, enabled=enabled
            )
        finally:
            # A timeout can follow a create the server did apply.
            self._invalidate_profile_cache(network_id, profile_id)

    async def update_schedule(
        self,
        schedule: Any,
        *,
        name: Optional[str] = None,
        days: Optional[List[str]] = None,
        start: Optional[str] = None,
        end: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Update a scheduled pause - returns raw Eero API response.

        The API's PUT is a full replace (``start``/``end`` required; an
        omitted ``enabled`` resets the pause to enabled), so this reads the
        profile, merges the supplied fields over the pause's current
        ``name``, ``days``, ``start``, ``end`` and ``enabled``, and PUTs all
        five. The response is the full PROFILE envelope. Live-verified
        2026-12-03 by read-back, including ``enabled`` being preserved when
        not supplied.

        .. warning::
            The read-modify-write is not atomic: a concurrent edit made
            between the read and the write is overwritten. Do not retry on
            failure.

        Args:
            schedule: The pause's own path/absolute URL (the ``url`` of an
                element from `get_schedules`), or an element carrying it.
                The pause is always re-read; cached values are not merged.
            name: New name, or ``None`` to keep the current one.
            days: New days (any case), or ``None`` to keep the current ones.
            start: New start time, or ``None`` to keep it.
            end: New end time, or ``None`` to keep it.
            enabled: New enabled state, or ``None`` to keep it.

        Raises:
            EeroValidationException: If ``schedule`` is not a pause's own
                path/URL (raised before any request).
            EeroNotFoundException: If the profile has no pause at that URL.
        """
        # Resolved first so bad input raises unmasked, before any request.
        owner = schedule_owner(schedule)
        try:
            return await self._api.schedule.update_schedule(
                schedule, name=name, days=days, start=start, end=end, enabled=enabled
            )
        finally:
            # A timeout or 5xx can follow a write the server did apply.
            self._invalidate_profile_cache(*owner)

    async def delete_schedule(self, schedule: Any) -> Dict[str, Any]:
        """Delete a scheduled pause via its own URL - returns raw Eero API response.

        Live-verified 2026-12-01. Only a pause's own URL is accepted; the
        envelope returned by `create_schedule` / `update_schedule` is the
        PROFILE and is refused. Invalidates the owning profile's cache.

        Args:
            schedule: The pause's own path/absolute URL, or an element
                carrying it.

        Raises:
            EeroValidationException: If ``schedule`` is not a pause's own
                path/URL (raised before any request).
        """
        owner = schedule_owner(schedule)
        try:
            return await self._api.schedule.delete_schedule(schedule)
        finally:
            self._invalidate_profile_cache(*owner)

    async def clear_profile_schedule(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Delete every scheduled pause currently set on a profile.

        Returns:
            A list of the raw API responses from each individual DELETE.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        try:
            return await self._api.schedule.clear_profile_schedule(network_id, profile_id)
        finally:
            # Deletes already sent stay applied when a later one fails.
            self._invalidate_profile_cache(network_id, profile_id)

    async def enable_bedtime(
        self,
        profile_id: str,
        start_time: str,
        end_time: str,
        days: Optional[List[str]] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Enable bedtime - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        try:
            return await self._api.schedule.enable_bedtime(
                network_id, profile_id, start_time, end_time, days
            )
        finally:
            self._invalidate_profile_cache(network_id, profile_id)

    async def set_weekday_bedtime(
        self,
        profile_id: str,
        start_time: str,
        end_time: str,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a weekday (Monday-Friday) bedtime for a profile - returns raw Eero API response.

        This CREATES a new schedule on every call; it does not update an
        existing one. The day set is ``eero.api.schedule.WEEKDAYS``
        (capitalised names, as the API requires; the create call is
        live-verified 2026-12-01). To change an existing bedtime use
        :meth:`update_schedule`, which merges over the current values; note
        that it is still an uncharacterised write (a non-atomic
        read-merge-write that logs a warning). Never retry a failed write in
        a loop.

        Args:
            profile_id: ID of the profile
            start_time: Time to start blocking (``HH:MM``)
            end_time: Time to end blocking (``HH:MM``)
            network_id: ID of the network (uses preferred if None)
            parent: The PROFILE's own envelope, if the caller has one. When
                omitted, no envelope is passed and the profile URL is built
                from the id. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        # No cached profile envelope is looked up here: only the caller's own.
        parent_kwargs: Dict[str, Any] = {} if parent is None else {"parent": parent}
        try:
            return await self._api.schedule.set_weekday_bedtime(
                network_id, profile_id, start_time, end_time, **parent_kwargs
            )
        finally:
            self._invalidate_profile_cache(network_id, profile_id)

    async def set_weekend_bedtime(
        self,
        profile_id: str,
        start_time: str,
        end_time: str,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a weekend (Saturday-Sunday) bedtime for a profile - returns raw Eero API response.

        This CREATES a new schedule on every call; it does not update an
        existing one. The day set is ``eero.api.schedule.WEEKEND``
        (capitalised names, as the API requires; the create call is
        live-verified 2026-12-01). To change an existing bedtime use
        :meth:`update_schedule`, which merges over the current values; note
        that it is still an uncharacterised write (a non-atomic
        read-merge-write that logs a warning). Never retry a failed write in
        a loop.

        Args:
            profile_id: ID of the profile
            start_time: Time to start blocking (``HH:MM``)
            end_time: Time to end blocking (``HH:MM``)
            network_id: ID of the network (uses preferred if None)
            parent: The PROFILE's own envelope, if the caller has one. When
                omitted, no envelope is passed and the profile URL is built
                from the id. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        parent_kwargs: Dict[str, Any] = {} if parent is None else {"parent": parent}
        try:
            return await self._api.schedule.set_weekend_bedtime(
                network_id, profile_id, start_time, end_time, **parent_kwargs
            )
        finally:
            self._invalidate_profile_cache(network_id, profile_id)

    # ==================== DNS ====================

    async def get_dns_settings(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get DNS settings - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.dns.get_dns_settings(network_id)

    def _invalidate_network_cache(self, network_id: str) -> None:
        """Drop the cached network snapshot after a write to it.

        DNS settings live inside the network resource, so any DNS write makes a
        cached snapshot stale. Mirrors `set_network_name` / `set_guest_network`.
        """
        self._cache_epoch += 1
        self._cache.get("network", {}).pop(self._network_cache_key(network_id), None)

    async def set_dns_caching(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set DNS caching - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.set_dns_caching(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_custom_dns(
        self, dns_servers: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set custom DNS from a mixed IPv4/IPv6 list - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.set_custom_dns(
            network_id, dns_servers, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_custom_dns_ipv4(
        self, dns_servers: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set IPv4 custom DNS, leaving IPv6 untouched - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.set_custom_dns_ipv4(
            network_id, dns_servers, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_custom_dns_ipv6(
        self, dns_servers: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set IPv6 custom DNS, leaving IPv4 untouched - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.set_custom_dns_ipv6(
            network_id, dns_servers, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def clear_custom_dns(
        self, family: Optional[str] = None, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Switch DNS back to automatic - returns raw Eero API response.

        Non-destructive: the API retains the configured servers. Pass
        family="ipv4" or "ipv6" to clear one family only.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.clear_custom_dns(
            network_id, family, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_dns_mode(
        self,
        mode: str,
        custom_servers: Optional[List[str]] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set DNS mode - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns.set_dns_mode(
            network_id, mode, custom_servers, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== SQM ====================

    async def get_sqm_settings(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get SQM settings - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.sqm.get_sqm_settings(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_sqm(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Enable or disable SQM (Smart Queue Management) - returns raw Eero API response.

        Sends a flat JSON body ``{"sqm": <bool>}`` to the network's
        ``settings`` link; live-verified 2026-12-01 by read-back of the
        network's ``sqm`` field (the query-parameter form returned 200
        without applying). No node rebooted in that verification (one
        network, not a guarantee), but settings-class writes elsewhere in
        this API have restarted the mesh: read `get_sqm_settings` first,
        only write when the stored value differs from the desired one, and
        never retry in a loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.sqm.set_sqm(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Device Priority ====================

    async def get_device_priority(
        self, device_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get device priority - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.devices.get_device(network_id, device_id)

    # ==================== Security ====================

    async def get_security_settings(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get security settings - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.security.get_security_settings(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_wpa3(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Set WPA3 - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_wpa3(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_band_steering(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set band steering - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_band_steering(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_upnp(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Set UPnP - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_upnp(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_ipv6(self, enabled: bool, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Set IPv6 - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_ipv6(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_ipv6_upstream(
        self,
        enabled: bool,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Set upstream (WAN-side) IPv6 only - returns raw Eero API response.

        Writes only ``ipv6_upstream``, the upstream connectivity toggle; it is
        not IPv6 DNS (see :meth:`set_custom_dns_ipv6`). :meth:`set_ipv6` and
        :meth:`configure_security` with ``ipv6=`` write both the upstream and
        downstream flags.

        .. warning::
            This is a settings-class write. Its side effects have not been
            confirmed against a live network, and the DNS write on the
            sibling ``networks/{id}/settings`` endpoint is confirmed to
            reboot every eero on the mesh. Treat this write as capable of
            doing the same: read the current configuration first, skip the
            write when it already matches, and never retry a failed write
            in a loop.

        Args:
            enabled: True to enable upstream IPv6, False to disable
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_ipv6_upstream(
            network_id, enabled, **self._network_parent_kwargs_or(network_id, parent)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def configure_security(
        self,
        wpa3: Optional[bool] = None,
        band_steering: Optional[bool] = None,
        upnp: Optional[bool] = None,
        ipv6: Optional[bool] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Configure security - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.configure_security(
            network_id,
            wpa3=wpa3,
            band_steering=band_steering,
            upnp=upnp,
            ipv6=ipv6,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Profile Devices ====================

    async def get_profile_devices(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get profile devices - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id)
        return await self._api.profiles.get_profile_devices(network_id, profile_id)

    async def set_profile_devices(
        self,
        profile_id: str,
        device_urls: List[str],
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set profile devices - returns raw Eero API response.

        Besides the profile's own entries, drops the cached entry of every
        device named in ``device_urls`` and the network's device list, which
        report the profile a device belongs to.

        Args:
            profile_id: The profile's bare ID, path, or absolute URL.
            device_urls: Device URLs (or ids) that replace the profile's devices.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        network_id = await self._ensure_network_id(network_id)
        response = await self._api.profiles.set_profile_devices(network_id, profile_id, device_urls)
        self._invalidate_profile_cache(network_id, profile_id)
        self._invalidate_device_cache(
            network_id, *(url for url in device_urls if isinstance(url, str) and url)
        )
        return response

    # ==================== Entitlements & Capabilities ====================

    async def get_entitlement_features(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the network's entitled features - returns raw Eero API response.

        Verified read. Any premium-status interpretation belongs to the caller.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.entitlements.get_features(network_id)

    async def get_upsell_features(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the network's upsell features - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.entitlements.get_upsell_features(network_id)

    async def get_model_capabilities(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get eero model capabilities for the network - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.entitlements.get_model_capabilities(network_id)

    async def get_premium_customer(self) -> Dict[str, Any]:
        """Get the account's premium customer record - returns raw Eero API response."""
        return await self._api.entitlements.get_premium_customer()

    # ==================== Events & Telemetry ====================

    async def get_app_events(
        self,
        network_id: Optional[str] = None,
        *,
        page_size: Optional[int] = None,
        timestamp: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get the network's app events - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.events.get_app_events(
            network_id,
            page_size=page_size,
            timestamp=timestamp,
            **self._network_parent_kwargs(network_id),
        )

    async def get_network_scan(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the network scan result - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.events.get_network_scan(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def get_channel_utilization(
        self,
        network_id: Optional[str] = None,
        *,
        start: str,
        end: str,
        busy_threshold: Optional[int] = None,
        eero_id: Optional[int] = None,
        band: Optional[str] = None,
        granularity: Optional[int] = None,
        gap_data_placeholder: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Get Wi-Fi channel utilisation series - returns raw Eero API response.

        Verified read with ``start`` and ``end``; the optional parameters
        follow the API's declared shape. Not cached (time-windowed).
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.events.get_channel_utilization(
            network_id,
            start=start,
            end=end,
            busy_threshold=busy_threshold,
            eero_id=eero_id,
            band=band,
            granularity=granularity,
            gap_data_placeholder=gap_data_placeholder,
            **self._network_parent_kwargs(network_id),
        )

    async def get_permissions(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the current user's permissions on the network - raw response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.permissions.get_permissions(
            network_id, **self._network_parent_kwargs(network_id)
        )

    # ==================== Notifications ====================

    async def get_notification_settings(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get notification settings - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.notifications.get_settings(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_notification_settings(
        self, settings: Mapping[str, bool], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set notification settings - returns raw Eero API response.

        Unverified write; read the settings first and skip when unchanged.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.notifications.set_settings(
            network_id, settings, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def has_unread_notifications(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the unread-notifications flag - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.notifications.has_unread(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def mark_notifications_read(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Mark notifications read - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.notifications.mark_read(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def get_notification_history(
        self, network_id: Optional[str] = None, *, timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get notification history - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.notifications.get_history(
            network_id, timestamp=timestamp, **self._network_parent_kwargs(network_id)
        )

    async def set_push_settings(self, settings: Mapping[str, bool]) -> Dict[str, Any]:
        """Set the account's push settings - returns raw Eero API response (unverified write)."""
        return await self._api.notifications.set_push_settings(settings)

    # ==================== DNS Policies (content filtering) ====================

    async def get_advanced_content_filter(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the advanced content filter - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.dns_policies.get_advanced_content_filter(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_network_ad_block(
        self,
        enabled: bool,
        network_id: Optional[str] = None,
        *,
        profiles: Optional[List[str]] = None,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Switch ad blocking on or off for the network or profiles - returns raw Eero API response.

        ``profiles`` REPLACES the previous profile list; an empty list with
        ``enabled=True`` means network-wide. Entries may be ids, paths or
        URLs. Omit ``profiles`` for the network-wide switch.

        .. warning::
            This write has not been confirmed against a live network, and it
            is a premium (Eero Plus / Eero Secure) feature
            (``EeroPremiumRequiredException`` otherwise). ``capable: true``
            under the network's ``capabilities`` does not mean the
            DNS-policy subsystem is enabled
            (``premium_dns.dns_policies_enabled``). Read :meth:`get_network` first
            and only write when the stored state differs; never retry a
            failed write in a loop.

        Invalidates the cached network, and every cached profile of the
        network when ``profiles`` is given.

        Args:
            enabled: True to switch ad blocking on, False to switch it off
            network_id: ID of the network (uses preferred if None)
            profiles: Profiles the switch applies to, or ``None`` to omit
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroException: If no network ID is available
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.set_network_ad_block(
            network_id,
            enabled,
            profiles=profiles,
            **self._network_parent_kwargs_or(network_id, parent),
        )
        self._invalidate_network_cache(network_id)
        if profiles is not None:
            self._invalidate_all_profile_caches(network_id)
        return response

    async def set_network_block_malware(
        self,
        enabled: bool,
        network_id: Optional[str] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Switch malware blocking on or off for the network - returns raw Eero API response.

        .. warning::
            This write has not been confirmed against a live network, and it
            is a premium (Eero Plus / Eero Secure) feature
            (``EeroPremiumRequiredException`` otherwise). ``capable: true``
            under the network's ``capabilities`` does not mean the
            DNS-policy subsystem is enabled
            (``premium_dns.dns_policies_enabled``). Read :meth:`get_network` first
            and only write when the stored state differs; never retry a
            failed write in a loop. The body key is validated client-side.

        Args:
            enabled: True to block malware, False to stop blocking it
            network_id: ID of the network (uses preferred if None)
            parent: The network's own envelope. When omitted, the cached
                network envelope is used if one is fresh. Read only.

        Returns:
            Raw API response: {"meta": {...}}

        Raises:
            EeroException: If no network ID is available
            EeroPremiumRequiredException: If the network is not on Eero
                Plus/Secure
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.set_network_block_malware(
            network_id, enabled, **self._network_parent_kwargs_or(network_id, parent)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def allow_domain(
        self,
        domain: str,
        network_id: Optional[str] = None,
        *,
        add_cname: Optional[bool] = None,
        reason_to_allow: Optional[int] = None,
        is_delete: Optional[bool] = None,
        keep_profiles: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Allow a domain for the network - returns raw Eero API response.

        Unverified write. Removal is expressed with ``is_delete=True``.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.allow_domain(
            network_id,
            domain,
            add_cname=add_cname,
            reason_to_allow=reason_to_allow,
            is_delete=is_delete,
            keep_profiles=keep_profiles,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    async def allow_cnames(
        self, domains: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Allow CNAME domains for the network - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.allow_cnames(
            network_id, domains, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def block_domain(
        self,
        domain: str,
        network_id: Optional[str] = None,
        *,
        is_delete: Optional[bool] = None,
        keep_profiles: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Block a domain for the network - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.block_domain(
            network_id,
            domain,
            is_delete=is_delete,
            keep_profiles=keep_profiles,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    async def allow_domain_for_profiles(
        self,
        domain: str,
        network_id: Optional[str] = None,
        *,
        profiles: List[str],
        override: Optional[bool] = None,
        add_cname: Optional[bool] = None,
        reason_to_allow: Optional[int] = None,
        is_delete: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Allow a domain for profiles - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.allow_domain_for_profiles(
            network_id,
            domain,
            profiles=profiles,
            override=override,
            add_cname=add_cname,
            reason_to_allow=reason_to_allow,
            is_delete=is_delete,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_profiles_list_cache(network_id)
        return response

    async def allow_cnames_for_profiles(
        self, domains: List[str], network_id: Optional[str] = None, *, profiles: List[str]
    ) -> Dict[str, Any]:
        """Allow CNAME domains for profiles - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.allow_cnames_for_profiles(
            network_id, domains, profiles=profiles, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_profiles_list_cache(network_id)
        return response

    async def block_domain_for_profiles(
        self,
        domain: str,
        network_id: Optional[str] = None,
        *,
        profiles: List[str],
        is_delete: Optional[bool] = None,
        override: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Block a domain for profiles - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.block_domain_for_profiles(
            network_id,
            domain,
            profiles=profiles,
            is_delete=is_delete,
            override=override,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_profiles_list_cache(network_id)
        return response

    async def get_dns_policy_applications(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get a profile's application policies - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.dns_policies.get_profile_applications(network_id, profile_id)

    async def set_profile_blocked_applications(
        self, profile_id: str, applications: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set a profile's blocked applications - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dns_policies.set_profile_blocked_applications(
            network_id, profile_id, applications
        )
        self._invalidate_profile_cache(network_id, profile_id)
        return response

    async def get_profile_dns_policies(
        self, profile_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get a profile's DNS-policy settings - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.dns_policies.get_profile_dns_policies(network_id, profile_id)

    async def set_profile_content_filters(
        self, profile_id: str, filters: Mapping[str, bool], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set a profile's content-category filters - returns raw Eero API response.

        .. note::
            Live-verified 2026-12-30 by read-back on one network with Eero
            Plus active and ``premium_dns.dns_policies_enabled`` true: all ten
            flags matched on and off, one at a time, no other flag changed,
            and no restart was seen in that test (the first write was watched
            for nine minutes), which is not a guarantee for other networks.
            Actual blocking was confirmed only for
            ``block_streaming_content``; for the other nine flags, only the
            stored values were confirmed.

        .. warning::
            A 200 alone proves nothing. This is a premium (Eero Plus / Eero
            Secure) feature and applies only when the network's DNS-policy
            subsystem is enabled (``premium_dns.dns_policies_enabled``);
            ``capable: true`` under the network's ``capabilities`` only means
            the feature is available. Without it, the write may raise
            ``EeroPremiumRequiredException``, or return 200 and change
            nothing. Observed 2026-12-03 with ``dns_policies_enabled`` false:
            the write returned 2xx and changed nothing on read-back. Read
            :meth:`get_profile_dns_policies` first, send only the flags that
            differ, and read back afterwards. Never retry a failed write in a
            loop.

        Invalidates the cached profile, the network's profiles list and the
        cached network whether or not the write succeeds, since a timeout can
        follow a write the server applied. The request is never retried.

        Args:
            profile_id: The profile's bare ID, path, or absolute URL
            filters: Flag name -> desired state, one or more of
                ``PROFILE_CONTENT_FILTER_FLAGS``. Not mutated.
            network_id: ID of the network (uses preferred if None)

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroException: If no network ID is available
            EeroValidationException: If ``filters`` is not a mapping, is
                empty, names an unknown flag, or has a non-bool value, or if
                ``profile_id`` or ``network_id`` is invalid
            EeroPremiumRequiredException: If the API reports that premium
                (Eero Plus/Secure) is required; the API may instead return 200
                and change nothing, so read back to confirm
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        try:
            return await self._api.dns_policies.set_profile_content_filters(
                network_id, profile_id, filters
            )
        finally:
            # A timeout can follow a write the server did apply, so evict on
            # every outcome; the exception, if any, still propagates.
            self._invalidate_profile_cache(network_id, profile_id)
            self._invalidate_network_cache(network_id)

    # ==================== Members, Invites & Admins ====================

    async def get_members(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the network's members - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.get_members(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def get_invites(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get pending invites - returns raw Eero API response (unverified: 403 on some accounts)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.get_invites(network_id)

    async def create_invite(self, *, role: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Create an invite - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.create_invite(network_id, role=role)

    async def update_invite(
        self, invite_id: str, *, invite_nickname: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Update an invite's nickname - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.update_invite(
            network_id, invite_id, invite_nickname=invite_nickname
        )

    async def delete_invite(
        self, invite_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete an invite - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.delete_invite(network_id, invite_id)

    async def respond_to_invite(
        self,
        *,
        accept: bool,
        invite_id: Optional[str] = None,
        invite_code: Optional[str] = None,
        network_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Respond to an invite - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.respond_to_invite(
            network_id, accept=accept, invite_id=invite_id, invite_code=invite_code
        )

    async def cancel_pending_admin(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Cancel a pending admin invite - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.cancel_pending_admin(network_id)

    async def promote_member(
        self, member_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Promote a member to admin - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.promote_member(network_id, member_id)

    async def remove_admin(self, user_id: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Remove an admin - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.members.remove_admin(network_id, user_id)

    async def query_invite(self, invite_code: str) -> Dict[str, Any]:
        """Look up an invite by code - returns raw Eero API response (unverified)."""
        return await self._api.members.query_invite(invite_code)

    # ==================== Account Profile ====================

    def _invalidate_account_cache(self) -> None:
        """Drop the cached account after a write to it.

        Also advances the cache epoch so an account read already in flight
        cannot restore the pre-write response.
        """
        self._cache_epoch += 1
        self._cache.pop("account", None)

    async def set_account_name(self, name: str) -> Dict[str, Any]:
        """Set the account name - returns raw Eero API response (unverified write)."""
        response = await self._api.account.set_name(name)
        self._invalidate_account_cache()
        return response

    async def set_account_email(self, email: str) -> Dict[str, Any]:
        """Start an account e-mail change - returns raw Eero API response (unverified write)."""
        return await self._api.account.set_email(email)

    async def verify_account_email(self, code: str) -> Dict[str, Any]:
        """Verify an account e-mail change - returns raw Eero API response (unverified write)."""
        response = await self._api.account.verify_email(code)
        self._invalidate_account_cache()
        return response

    async def set_account_phone(self, phone: str) -> Dict[str, Any]:
        """Start an account phone change - returns raw Eero API response (unverified write)."""
        return await self._api.account.set_phone(phone)

    async def verify_account_phone(self, code: str) -> Dict[str, Any]:
        """Verify an account phone change - returns raw Eero API response (unverified write)."""
        response = await self._api.account.verify_phone(code)
        self._invalidate_account_cache()
        return response

    async def set_account_consents(self, *, marketing_emails: bool) -> Dict[str, Any]:
        """Set account consents - returns raw Eero API response (unverified write)."""
        response = await self._api.account.set_consents(marketing_emails=marketing_emails)
        self._invalidate_account_cache()
        return response

    async def get_sms_countries(self) -> Dict[str, Any]:
        """Get the SMS country list - returns raw Eero API response."""
        return await self._api.account.get_sms_countries()

    # ==================== DHCP, Connection Mode & NAT ====================

    async def set_dhcp(
        self,
        network_id: Optional[str] = None,
        *,
        mode: Optional[str] = None,
        custom: Optional[Mapping[str, Any]] = None,
        custom_v2: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Set DHCP configuration - returns raw Eero API response.

        Settings-class write confirmed (issue #136) to restart every eero on
        the mesh -- roughly an eight-minute outage each time, the same
        behaviour already confirmed for the DNS write on this endpoint. Read
        the network first and skip when unchanged; never retry.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dhcp.set_dhcp(
            network_id,
            mode=mode,
            custom=custom,
            custom_v2=custom_v2,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_connection_mode(
        self, mode: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the WAN connection mode - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dhcp.set_connection_mode(
            network_id, mode, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_nat_port_randomization(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set NAT port randomisation - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.dhcp.set_nat_port_randomization(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_pppoe(
        self, eero_serial_or_id: str, *, username: str, password: str
    ) -> Dict[str, Any]:
        """Set PPPoE credentials on an eero - returns raw Eero API response (unverified write)."""
        return await self._api.dhcp.set_pppoe(
            eero_serial_or_id, username=username, password=password
        )

    # ==================== WPA3 per band, MLO, Fast Transition, Passpoint ====================

    async def get_wpa3_per_band(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get WPA3 mode per band - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.wpa3.get_wpa3_per_band(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_wpa3_per_band(
        self,
        network_id: Optional[str] = None,
        *,
        band_2_4_ghz: Optional[str] = None,
        band_5_ghz: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Set WPA3 mode per band - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.wpa3.set_wpa3_per_band(
            network_id,
            band_2_4_ghz=band_2_4_ghz,
            band_5_ghz=band_5_ghz,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_mlo_mode(self, mode: str, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Set multi-link operation mode - raw response (restarts every eero).

        .. warning::
            **This write restarts every eero on the network.** Read the
            current configuration first, skip the write when it already
            matches, and never retry a failed write in a loop.

            Live-verified 2026-12-30 by read-back on one network:
            ``"disabled"`` to ``"multi"`` and back both matched, and each
            write restarted all four eeros, with internet access down for
            about one minute. ``"single"`` was refused with HTTP 400 while the
            mode was ``"disabled"``; the reason was not captured, and it may
            work on other networks.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_mlo_mode(
            network_id, mode, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def get_fast_transition(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the fast-transition setting - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.security.get_fast_transition(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_fast_transition(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set fast transition - returns raw Eero API response.

        Live-verified 2026-12-30 by read-back on one network; no restart
        was seen in that test (watched for about ten minutes on and five
        minutes after the restore), which is not a guarantee for other
        networks. Read :meth:`get_fast_transition` first, and
        skip the write when it already matches. Never retry a failed write in
        a loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_fast_transition(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_passpoint_enabled(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable or disable Passpoint - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_passpoint_enabled(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def set_proxied_nodes(
        self, enabled: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable or disable proxied nodes - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.security.set_proxied_nodes(
            network_id, enabled, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Power Saving ====================

    async def set_power_saving(
        self,
        network_id: Optional[str] = None,
        *,
        enable: Optional[bool] = None,
        power_saving_schedule_enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Set power saving - returns raw Eero API response.

        ``enable`` is live-verified 2026-12-30 by read-back on one network; no
        restart was seen in that test (watched for about ten minutes on and
        five minutes after the restore), which is not a guarantee for other
        networks. ``power_saving_schedule_enabled`` was not
        tested, so a call that supplies it logs a warning. Read the current
        settings first, and skip the write when they already match. Never
        retry a failed write in a loop.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.power_saving.set_power_saving(
            network_id,
            enable=enable,
            power_saving_schedule_enabled=power_saving_schedule_enabled,
            **self._network_parent_kwargs(network_id),
        )
        self._invalidate_network_cache(network_id)
        return response

    async def get_power_saving_schedules(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get power-saving schedules - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.power_saving.get_schedules(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def create_power_saving_schedule(
        self,
        network_id: Optional[str] = None,
        *,
        name: str,
        days: List[str],
        start_time: str,
        end_time: str,
        enabled: bool = True,
    ) -> Dict[str, Any]:
        """Create a power-saving schedule - returns raw Eero API response.

        Live-verified 2026-12-03 (read-back, no node reboot). ``days`` must be
        full day names; any case is accepted and sent capitalised (the API
        refuses ``"mon"`` and ``"monday"``). Anything else raises
        ``EeroValidationException`` before any request.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.power_saving.create_schedule(
            network_id,
            name=name,
            days=days,
            start_time=start_time,
            end_time=end_time,
            enabled=enabled,
        )

    async def update_power_saving_schedule(
        self,
        schedule_id: str,
        network_id: Optional[str] = None,
        *,
        name: Optional[str] = None,
        days: Optional[List[str]] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        enabled: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Update a power-saving schedule - returns raw Eero API response.

        Live-verified 2026-12-03: a partial update changes only the supplied
        fields. ``days`` (when supplied) is normalised like
        `create_power_saving_schedule`.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.power_saving.update_schedule(
            network_id,
            schedule_id,
            name=name,
            days=days,
            start_time=start_time,
            end_time=end_time,
            enabled=enabled,
        )

    async def delete_power_saving_schedule(
        self, schedule_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete a power-saving schedule - returns raw Eero API response.

        Live-verified 2026-12-03 (read-back, no node reboot).
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.power_saving.delete_schedule(network_id, schedule_id)

    # ==================== Dynamic DNS ====================

    async def enable_ddns(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Enable dynamic DNS - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.ddns.enable(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    async def disable_ddns(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Disable dynamic DNS - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.ddns.disable(
            network_id, **self._network_parent_kwargs(network_id)
        )
        self._invalidate_network_cache(network_id)
        return response

    # ==================== Backup Access Points ====================

    async def list_backup_access_points(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """List Wi-Fi backup access points - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.list(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def add_backup_access_point(
        self,
        network_id: Optional[str] = None,
        *,
        ssid: str,
        password: str,
        uuid: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a backup access point - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.add(
            network_id, ssid=ssid, password=password, uuid=uuid
        )

    async def update_backup_access_point(
        self,
        backup_network_id: str,
        network_id: Optional[str] = None,
        *,
        ssid: Optional[str] = None,
        password: Optional[str] = None,
        enabled: Optional[bool] = None,
        uuid: Optional[str] = None,
        connectivity: Optional[Mapping[str, Any]] = None,
        created: Optional[str] = None,
        last_updated_at: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update a backup access point - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.update(
            network_id,
            backup_network_id,
            ssid=ssid,
            password=password,
            enabled=enabled,
            uuid=uuid,
            connectivity=connectivity,
            created=created,
            last_updated_at=last_updated_at,
        )

    async def delete_backup_access_point(
        self, backup_network_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete a backup access point - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.delete_backup_access_point(
            network_id, backup_network_id
        )

    async def rearrange_backup_access_points(
        self, order: List[str], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Reorder backup access points - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.rearrange(network_id, order)

    async def discover_backup_ssids(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get discovered backup SSIDs - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.discover_ssids(network_id)

    async def start_backup_ssid_discovery(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Start backup SSID discovery - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.start_ssid_discovery(network_id)

    async def backup_connectivity_check(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Run a backup connectivity check - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.backup_access_points.connectivity_check(network_id)

    # ==================== Subnets ====================

    async def get_subnets_config(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the subnets configuration - returns raw Eero API response (verified read)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.subnets.get_config(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_subnets_config(
        self, config: Mapping[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the subnets configuration - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.subnets.set_config(network_id, config)
        self._invalidate_network_cache(network_id)
        return response

    async def delete_subnet(
        self, subnet_type: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Delete a subnet - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.subnets.delete_subnet(network_id, subnet_type)
        self._invalidate_network_cache(network_id)
        return response

    async def set_subnet_content_filters(
        self, filters: Mapping[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set subnet content filters - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.subnets.set_content_filters(network_id, filters)

    async def get_subnet_content_filters(
        self, subnet_id: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get a subnet's content filters - returns raw Eero API response."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.subnets.get_content_filters(network_id, subnet_id)

    # ==================== Multi-static IP & Secondary WAN ====================

    async def get_multistaticip(self, network_id: Optional[str] = None) -> Dict[str, Any]:
        """Get the multi-static-IP configuration - returns raw Eero API response.

        The API answers 404 with ``error.network.multistaticip_not_found`` on
        a network without the feature.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        return await self._api.wan.get_multistaticip(
            network_id, **self._network_parent_kwargs(network_id)
        )

    async def set_multistaticip(
        self, config: Mapping[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the multi-static-IP configuration - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.wan.set_multistaticip(network_id, config)
        self._invalidate_network_cache(network_id)
        return response

    async def set_secondary_wan_config(
        self, config: Mapping[str, Any], network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Set the secondary WAN configuration - raw response (unverified; may reboot the mesh)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.wan.set_secondary_wan_config(network_id, config)
        self._invalidate_network_cache(network_id)
        return response

    async def set_device_secondary_wan_access(
        self, mac: str, *, deny: bool, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Allow or deny a device's secondary WAN access - raw response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.wan.set_device_secondary_wan_access(network_id, mac, deny=deny)
        self._invalidate_device_cache(network_id, mac)
        return response

    # ==================== Eero Node & Port Actions ====================

    async def node_action(
        self, eero_id: str, action: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run a node action (port power cycle, optionally with reboot) - raw response.

        Unverified write; the reboot variant restarts the node.
        """
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.node_action(
            eero_id, action, **self._eero_parent_kwargs(network_id, eero_id)
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def port_action(
        self, eero_id: str, interface_number: str, action: str, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run a port action on an eero - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.port_action(eero_id, interface_number, action)
        self._invalidate_eeros_cache(network_id)
        return response

    async def led_cycle(
        self, eero_serial: str, *, colors: Any, duration: str, time_per_color: str
    ) -> Dict[str, Any]:
        """Cycle an eero's LED colours - returns raw Eero API response (unverified write)."""
        return await self._api.eeros.led_cycle(
            eero_serial, colors=colors, duration=duration, time_per_color=time_per_color
        )

    async def nightlight_override(
        self, eero_id: str, *, brightness_percentage: int, network_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Override the nightlight brightness - returns raw Eero API response (unverified write)."""
        network_id = await self._ensure_network_id(network_id, auto_discover=False)
        response = await self._api.eeros.nightlight_override(
            eero_id, brightness_percentage=brightness_percentage
        )
        self._invalidate_eeros_cache(network_id)
        return response

    async def get_eero_support(self, eero_serial: str) -> Dict[str, Any]:
        """Get an eero's support record - returns raw Eero API response (404 on some nodes)."""
        return await self._api.eeros.get_eero_support(eero_serial)
