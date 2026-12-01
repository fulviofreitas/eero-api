"""SQM/QoS API for Eero (Smart Queue Management).

IMPORTANT: This module returns RAW responses from the Eero Cloud API.
All data extraction, field mapping, and transformation must be done by downstream clients.

SQM is a single boolean toggle on the network's ``settings`` resource,
written as a flat JSON body (``{"sqm": true}``) -- there is no API counterpart
for per-direction bandwidth limits or an explicit "auto" mode.
"""

from typing import Any, Dict, Mapping, Optional

from ..const import API_ENDPOINT
from ..exceptions import EeroAuthenticationException
from ..logging import get_secure_logger
from ._writes import as_envelope
from .auth import AuthAPI
from .base import AuthenticatedAPI
from .links import Envelope, resource_url, self_url, sub_resource_url

_LOGGER = get_secure_logger(__name__)


def _network_own_url(network_id: str, parent: Optional[Envelope]) -> str:
    """Resolve a network's own URL, preferring its parent envelope's ``url``."""
    if parent is not None:
        own = self_url(parent)
        if own is not None:
            return own
    return resource_url(network_id, "networks/{id}")


class SqmAPI(AuthenticatedAPI):
    """SQM/QoS API for Eero.

    Manages the Smart Queue Management (SQM) on/off toggle.

    All methods return raw, unmodified JSON responses from the Eero Cloud API.
    Response format: {"meta": {...}, "data": {...}}
    """

    def __init__(self, auth_api: AuthAPI) -> None:
        """Initialize the SqmAPI.

        Args:
            auth_api: Authentication API instance
        """
        super().__init__(auth_api, API_ENDPOINT)

    async def get_sqm_settings(
        self, network_id: str, *, parent: Optional[Mapping[str, Any]] = None
    ) -> Dict[str, Any]:
        """Get SQM/QoS settings for a network - returns raw Eero API response.

        SQM settings are included in the network data, under the ``sqm``
        field.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            parent: The network's own cached envelope, if the caller has
                one. Read only; never mutated.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        _LOGGER.debug("Getting SQM settings for network %s", network_id)
        return await self.get(
            _network_own_url(network_id, as_envelope(parent)), auth_token=auth_token
        )

    async def set_sqm(
        self, network_id: str, enabled: bool, *, parent: Optional[Mapping[str, Any]] = None
    ) -> Dict[str, Any]:
        """Enable or disable SQM (Smart Queue Management) - returns raw Eero API response.

        Issues a PUT to the network's ``settings`` link with a flat JSON
        body, ``{"sqm": <bool>}``. The response is the full network
        envelope, with the new value under ``data.sqm``.

        .. note::
            Live-verified 2026-12-01 by read-back of the network's ``sqm``
            field: ``{"sqm": true}`` flipped it to true and ``{"sqm": false}``
            restored it, each confirmed seconds and minutes after the write.
            The earlier query-parameter form (``?sqm=true`` with no body)
            returned 200 without applying anything, which is why it was
            replaced. No node rebooted in that verification (one network, so
            not a guarantee): settings-class writes elsewhere in this API
            have restarted the mesh, so read `get_sqm_settings` first, only
            write when the stored value differs from the desired one, and
            never retry in a loop.

        Args:
            network_id: A bare network ID, API-returned path, or absolute URL.
            enabled: True to enable SQM, False to disable.
            parent: The network's own cached envelope, if the caller has
                one; when supplied, its published ``settings`` link is used
                instead of the default template. Read only; never mutated.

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
            network_id, "networks/{id}/settings", link="settings", parent=as_envelope(parent)
        )
        _LOGGER.debug("Setting SQM to %s for network %s", enabled, network_id)
        return await self.put(url, auth_token=auth_token, json={"sqm": bool(enabled)})
