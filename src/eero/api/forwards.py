"""Port Forwards API for Eero.

IMPORTANT: This module returns RAW responses from the Eero Cloud API.
All data extraction, field mapping, and transformation must be done by downstream clients.

A forward's body has exactly six fields: ``client_port``, ``description``,
``enabled``, ``gateway_port``, ``ip``, ``protocol`` (plus its own ``url``).
This module passes bodies through unchanged -- it does not validate or
default any of these fields.
"""

from typing import Any, Dict, Mapping, Optional

from ..const import API_ENDPOINT, API_VERSION_DEFAULT
from ..exceptions import EeroAuthenticationException, EeroValidationException
from ..logging import get_secure_logger
from ._params import resolve_nested_url
from ._writes import as_envelope, warn_uncharacterised_write
from .auth import AuthAPI
from .base import AuthenticatedAPI, id_from_url
from .links import require_family_path, rewrite_version, self_url, sub_resource_url

_LOGGER = get_secure_logger(__name__)

_FORWARD_FAMILY = "networks/{id}/forwards/{id}"


def _resolve_forward_url(forward: Any, network: Optional[str] = None) -> str:
    """Resolve a forward's own URL from a URL, path, bare ID, or envelope.

    Args:
        forward: Either the forward's bare ID (requires ``network``), a
            path/absolute URL as previously returned by the API, or the
            forward's own cached envelope (full or ``data``).
        network: ID of the network the forward belongs to. Required only
            when ``forward`` is a bare ID rather than a path/URL/envelope.

    Returns:
        The absolute URL of the forward resource.

    Raises:
        EeroValidationException: If ``forward`` is a mapping with no
            resolvable ``url`` field, a path/URL or envelope that is not a
            forward under ``networks/{id}/forwards/{id}`` (or does not match
            ``network`` when supplied), a bare ID given without ``network``,
            or neither a string nor a mapping.
    """
    if isinstance(forward, Mapping):
        envelope = as_envelope(forward)
        url = self_url(envelope) if envelope is not None else None
        if url is None:
            raise EeroValidationException("forward", "envelope has no resolvable 'url' field")
        network_in_url = require_family_path(url, _FORWARD_FAMILY, field="forward")[0]
        if network is not None and network != "":
            expected_network = id_from_url(network)
            if network_in_url != expected_network:
                raise EeroValidationException("forward", "must belong to the addressed network")
        return url
    if isinstance(forward, str):
        if forward.startswith(("http://", "https://", "/")):
            # ``network`` is never consulted by resolve_nested_url's
            # path/URL branch, so a missing network is harmless here.
            return resolve_nested_url(network or "", forward, prefix="forwards")
        if network is None:
            raise EeroValidationException(
                "network", "required when 'forward' is a bare ID rather than a path/URL"
            )
        return resolve_nested_url(network, forward, prefix="forwards")
    raise EeroValidationException(
        "forward", "must be a bare ID, a URL/path string, or a forward envelope (mapping)"
    )


class ForwardsAPI(AuthenticatedAPI):
    """Port Forwards API for Eero.

    All methods return raw, unmodified JSON responses from the Eero Cloud API.
    Response format: {"meta": {...}, "data": {...}}
    """

    def __init__(self, auth_api: AuthAPI) -> None:
        """Initialize the ForwardsAPI.

        Args:
            auth_api: Authentication API instance
        """
        super().__init__(auth_api, API_ENDPOINT)

    async def get_forwards(
        self, network: str, *, parent: Optional[Mapping[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get port forwards - returns raw Eero API response.

        Pinned to API version 2.2 regardless of what version a parent
        envelope's published ``forwards`` link names -- a current
        ``User-Agent`` causes the API to publish this link on 2.3 (see
        issue #135); the response shape is unchanged across versions, but
        this method is pinned for safety, the same as ``get_support`` and
        ``get_routing``.

        Args:
            network: ID of the network to get forwards from.
            parent: The cached network envelope, if the caller has one.
                Preferred over ``network`` to resolve the ``forwards`` link
                when supplied, after being pinned back to 2.2. Never
                mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": [...]}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network,
            "networks/{id}/forwards",
            link="forwards",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        url = rewrite_version(url, API_VERSION_DEFAULT)
        _LOGGER.debug("Getting forwards for network %s", network)
        return await self.get(url, auth_token=auth_token)

    async def create_forward(
        self,
        network: str,
        forward_data: Dict[str, Any],
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a port forward - returns raw Eero API response.

        Args:
            network: ID of the network.
            forward_data: Forward body, passed through unchanged. The API's
                declared fields are ``client_port``, ``description``,
                ``enabled``, ``gateway_port``, ``ip``, ``protocol``.
            parent: The cached network envelope, if the caller has one.
                Preferred over ``network`` to resolve the ``forwards`` link
                when supplied.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = sub_resource_url(
            network,
            "networks/{id}/forwards",
            link="forwards",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )
        warn_uncharacterised_write(_LOGGER, "create forward for network")
        _LOGGER.debug("Creating forward for network %s: %s", network, sorted(forward_data))
        return await self.post(url, auth_token=auth_token, json=forward_data)

    async def update_forward(
        self,
        forward: Any,
        data: Dict[str, Any],
        *,
        network: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Update a port forward via its own URL - returns raw Eero API response.

        Args:
            forward: The forward's bare ID (requires ``network``), its own
                path/absolute URL, or its cached envelope.
            data: Forward body, passed through unchanged.
            network: ID of the network the forward belongs to. Required
                only when ``forward`` is a bare ID.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``forward`` cannot be resolved to a URL
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = _resolve_forward_url(forward, network)
        warn_uncharacterised_write(_LOGGER, "update_forward")
        _LOGGER.debug("Updating forward at %s: %s", url, sorted(data))
        return await self.put(url, auth_token=auth_token, json=data)

    async def delete_forward(self, network: str, forward: str) -> Dict[str, Any]:
        """Delete a port forward - returns raw Eero API response.

        Args:
            network: ID of the network.
            forward: The forward's bare ID, path, or absolute URL.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = resolve_nested_url(network, forward, prefix="forwards")
        warn_uncharacterised_write(_LOGGER, "delete forward for network")
        _LOGGER.debug("Deleting forward %s for network %s", forward, network)
        return await self.delete(url, auth_token=auth_token)
