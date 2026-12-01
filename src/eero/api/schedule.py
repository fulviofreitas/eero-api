"""Schedule API for Eero profile internet access schedules.

IMPORTANT: This module returns RAW responses from the Eero Cloud API.
All data extraction, field mapping, and transformation must be done by downstream clients.

Scheduled pauses are sub-resources of a profile. They are created with a POST
to ``networks/{id}/profiles/{profile}/schedules`` and are updated/deleted
through their own URL (``.../schedules/{id}``). They are not readable through
either of those: a GET on the collection or on a pause's own URL returns 404
(live-verified 2026-12-01), so the only read path is the ``schedule`` array on
the profile resource itself (see `ScheduleAPI.get_schedules`). Each element of
that array carries ``url``, ``name``, ``enabled``, ``days``, ``start`` and
``end`` and no ``id``.

Live-verified 2026-12-01 against a throwaway profile:

* Day names must be capitalised (``"Monday"``); lowercase is refused with 400.
  The SDK accepts any case and sends the capitalised form.
* POST (create) and PUT (update) return the full PROFILE envelope, not the
  pause. DELETE succeeds with a 2xx.
* PUT is a full replace: ``start`` and ``end`` are required (400 otherwise),
  and an omitted ``enabled`` resets a disabled pause to enabled.
  `ScheduleAPI.update_schedule` therefore reads, merges and writes all five
  fields.

.. warning::
    `ScheduleAPI.update_schedule` is a non-atomic read-modify-write and still
    logs a warning via `eero.api._writes.warn_uncharacterised_write`: a PUT
    body carrying all five fields has not been sent live. Do not retry a
    failed write.
"""

from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple
from urllib.parse import urlsplit

from ..const import API_ENDPOINT, API_VERSION_DEFAULT
from ..exceptions import (
    EeroAPIException,
    EeroAuthenticationException,
    EeroNotFoundException,
    EeroValidationException,
)
from ..logging import get_secure_logger
from ._params import resolve_nested_url
from ._writes import as_envelope, warn_uncharacterised_write
from .auth import AuthAPI
from .base import AuthenticatedAPI
from .links import require_family_path, resource_url, self_url

_LOGGER = get_secure_logger(__name__)

#: The shape of a scheduled pause's own path, after the version segment.
_SCHEDULE_FAMILY = "networks/{id}/profiles/{id}/schedules/{id}"
_UPDATE_FIELDS = ("name", "days", "start", "end", "enabled")
_PROFILE_FAMILY = "networks/{id}/profiles/{id}"

#: All seven days, used as the default scope for `enable_bedtime`. The API
#: requires the capitalised form.
ALL_DAYS = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)

WEEKDAYS = ALL_DAYS[:5]
WEEKEND = ALL_DAYS[5:]

_DAYS_BY_LOWER = {day.lower(): day for day in ALL_DAYS}


def _normalise_days(days: Any) -> List[str]:
    """Return ``days`` as the capitalised names the API requires.

    Args:
        days: A non-empty list or tuple of English day names in any case
            (``"monday"``, ``"MONDAY"``, ``"Monday"``).

    Returns:
        The same days, in the same order, capitalised (``"Monday"``).

    Raises:
        EeroValidationException: If ``days`` is not a list or tuple, is
            empty, or contains anything other than the seven day names.
    """
    if isinstance(days, str) or not isinstance(days, Sequence) or not days:
        raise EeroValidationException("days", "must be a non-empty list of day names")
    normalised: List[str] = []
    for day in days:
        canonical = _DAYS_BY_LOWER.get(day.strip().lower()) if isinstance(day, str) else None
        if canonical is None:
            raise EeroValidationException(
                "days", f"each day must be one of {', '.join(ALL_DAYS)} (any case)"
            )
        normalised.append(canonical)
    return normalised


def _resolve_schedule_url(schedule: Any) -> str:
    """Resolve a scheduled pause's own URL from a path, URL, or envelope.

    Args:
        schedule: Either a path/absolute URL as previously returned by the
            API, or the pause's own cached envelope (full or ``data``).

    Returns:
        The absolute URL of the pause resource.

    Raises:
        EeroValidationException: If ``schedule`` is a mapping with no
            resolvable ``url`` field, a bare identifier, a path/URL that is
            not a scheduled pause
            (``/<version>/networks/{id}/profiles/{id}/schedules/{id}``), or
            neither a string nor a mapping.

    A path or URL a caller supplies, and the ``url`` of an envelope, are both
    confined to that shape, so a write cannot be redirected to another
    resource on the API host. The confinement of envelopes matters because
    `create_schedule` and `update_schedule` return the full PROFILE envelope:
    handing one to `delete_schedule` would otherwise DELETE the profile. A bare
    identifier is refused: a pause lives under a network and a profile that
    the update and delete methods are not given, so the id alone cannot be
    resolved, and placing it under the version root would address whatever
    one-segment endpoint shares its name.
    """
    if isinstance(schedule, Mapping):
        envelope = as_envelope(schedule)
        url = self_url(envelope) if envelope is not None else None
        if url is None:
            raise EeroValidationException("schedule", "envelope has no resolvable 'url' field")
        require_family_path(url, _SCHEDULE_FAMILY, field="schedule")
        return url
    if isinstance(schedule, str):
        if not (schedule.startswith("/") or schedule.lower().startswith(("http://", "https://"))):
            raise EeroValidationException(
                "schedule",
                "must be the schedule's path, absolute URL or envelope; "
                "a bare id cannot be resolved",
            )
        url = resource_url(schedule, "{id}")
        require_family_path(url, _SCHEDULE_FAMILY, field="schedule")
        return url
    raise EeroValidationException(
        "schedule", "must be a URL/path string or a pause envelope (mapping)"
    )


def schedule_owner(schedule: Any) -> Tuple[str, str]:
    """Return the ``(network_id, profile_id)`` that own a scheduled pause.

    Args:
        schedule: A pause path, URL or envelope, as accepted by
            `update_schedule` and `delete_schedule`.

    Returns:
        The network and profile identifiers carried by the pause's URL.

    Raises:
        EeroValidationException: If ``schedule`` cannot be resolved to a
            scheduled pause's URL.
    """
    network_id, profile_id, _ = require_family_path(
        _resolve_schedule_url(schedule), _SCHEDULE_FAMILY, field="schedule"
    )
    return network_id, profile_id


def _schedule_list(profile_response: Mapping[str, Any]) -> List[Dict[str, Any]]:
    """Return the ``schedule`` array of a profile response, or ``[]``."""
    data = profile_response.get("data")
    schedule = data.get("schedule") if isinstance(data, Mapping) else None
    return schedule if isinstance(schedule, list) else []


def _ids_of(url: Any) -> Optional[Tuple[str, ...]]:
    """Return the (network, profile, schedule) ids of a schedule URL, or ``None``.

    Ignores the API version, so ``/2.3/...`` and ``/2.2/...`` match.
    """
    if not isinstance(url, str):
        return None
    try:
        return require_family_path(url, _SCHEDULE_FAMILY, field="schedule")
    except EeroValidationException:
        return None


def _path_of(url: str) -> str:
    """Return a URL's path without a trailing slash, for host-agnostic matching."""
    return urlsplit(url).path.rstrip("/")


class ScheduleAPI(AuthenticatedAPI):
    """Schedule API for Eero.

    Manages internet access schedules (scheduled pauses) for profiles,
    including bedtime restrictions and custom time blocks.

    Every method returns the raw JSON response from the Eero Cloud API,
    ``{"meta": {...}, "data": {...}}``, except `get_schedules`, whose ``data``
    is derived: the ``schedule`` array of the profile response (the elements
    themselves are unmodified).
    """

    def __init__(self, auth_api: AuthAPI) -> None:
        """Initialize the ScheduleAPI.

        Args:
            auth_api: Authentication API instance
        """
        super().__init__(auth_api, API_ENDPOINT)

    def _schedules_url(
        self, network: str, profile: str, parent: Optional[Mapping[str, Any]]
    ) -> str:
        """Resolve the schedules collection URL for a profile.

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            parent: The profile's own cached envelope, if the caller has
                one; its ``schedules`` link is preferred when present.

        Returns:
            The absolute schedules-collection URL.

        Raises:
            EeroValidationException: If ``profile`` is not a non-empty
                string, or ``network``/``profile`` cannot be resolved to a
                valid URL.
        """
        return resolve_nested_url(
            network,
            profile,
            prefix="profiles",
            suffix="/schedules",
            link="schedules",
            parent=as_envelope(parent),
            version=API_VERSION_DEFAULT,
        )

    def _profile_url(self, network: str, profile: str, parent: Optional[Mapping[str, Any]]) -> str:
        """Resolve a profile's own URL.

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            parent: The profile's own cached envelope, if the caller has
                one; its own ``url`` is preferred when present.

        Returns:
            The absolute profile URL.

        Raises:
            EeroValidationException: If the profile cannot be resolved, or
                ``parent`` carries a ``url`` that is not a profile's URL
                (``/<version>/networks/{id}/profiles/{id}``), e.g. a network
                envelope.
        """
        envelope = as_envelope(parent)
        own = self_url(envelope) if envelope is not None else None
        if own is not None:
            require_family_path(own, _PROFILE_FAMILY, field="parent")
            return own
        return resolve_nested_url(network, profile, prefix="profiles", version=API_VERSION_DEFAULT)

    async def get_schedules(
        self,
        network: str,
        profile: str,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Get the scheduled pauses for a profile.

        .. note::
            Unlike the other reads in this SDK, this is derived from the
            profile resource: the schedules collection GET returns 404
            whether or not pauses exist (live-verified 2026-12-01), so this
            GETs the profile itself and returns its ``schedule`` array. This
            is the one place the module reshapes a response; the ``meta`` is
            the profile response's, and each element is passed through
            unmodified (``url``, ``name``, ``enabled``, ``days``, ``start``,
            ``end``; no ``id``).

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            parent: The profile's own cached envelope, if the caller has
                one. Its own ``url`` is used when present. Never mutated.

        Returns:
            ``{"meta": {...}, "data": [...]}`` where ``data`` is the
            profile's ``schedule`` list (empty when the profile has none).

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``parent`` is not the profile's own
                envelope (its ``url`` is not a profile path)
            EeroAPIException: If the API returns an error
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._profile_url(network, profile, parent)
        _LOGGER.debug("Getting schedules for profile %s", profile)
        response = await self.get(url, auth_token=auth_token)
        return {"meta": response.get("meta"), "data": _schedule_list(response)}

    async def create_schedule(
        self,
        network: str,
        profile: str,
        *,
        name: str,
        days: List[str],
        start: str,
        end: str,
        enabled: bool = True,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a scheduled pause for a profile - returns raw Eero API response.

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            name: Name of the schedule.
            days: Days the pause applies to, e.g. ``["Monday", "Tuesday"]``.
                Any case is accepted; the capitalised form is sent.
            start: Start time (``HH:MM``).
            end: End time (``HH:MM``).
            enabled: Whether the schedule is active. Defaults to ``True``.
            parent: The profile's own cached envelope, if the caller has one.

        Returns:
            Raw API response: the full PROFILE envelope
            ({"meta": {...}, "data": {...}}), not the new pause. Read the
            pause from ``data["schedule"]``.

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``days`` is empty or holds anything
                other than the seven day names
            EeroAPIException: If the API returns an error

        .. note::
            Live-verified 2026-12-01 on a throwaway profile: a POST with
            capitalised days and ``enabled: false`` created a disabled pause,
            confirmed by read-back of the profile's ``schedule`` array. The
            response is the full profile envelope. Lowercase day names are
            refused with 400, which is why days are normalised here.
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = self._schedules_url(network, profile, parent)
        payload = {
            "name": name,
            "days": _normalise_days(days),
            "start": start,
            "end": end,
            "enabled": enabled,
        }

        _LOGGER.debug("Creating schedule '%s' for profile %s", name, profile)
        return await self.post(url, auth_token=auth_token, json=payload)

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
        """Update a scheduled pause by read, merge, write.

        The API's PUT is a full replace: ``start`` and ``end`` are required
        (400 otherwise) and an omitted ``enabled`` resets a disabled pause to
        enabled. So this reads the owning profile, takes the pause's current
        ``name``, ``days``, ``start``, ``end`` and ``enabled``, overlays the
        fields supplied, and PUTs all five. A pause is always read fresh; a
        cached envelope passed as ``schedule`` is used only to locate it.

        Args:
            schedule: The pause's own path or absolute URL (as found in
                `get_schedules`), or an element/envelope carrying its
                ``url``. A bare id is rejected: this method is not given the
                network and profile the pause lives under.
            name: New name, or ``None`` to keep the current one.
            days: New days (any case), or ``None`` to keep the current ones.
            start: New start time (``HH:MM``), or ``None`` to keep it.
            end: New end time (``HH:MM``), or ``None`` to keep it.
            enabled: New enabled state, or ``None`` to keep it.

        Returns:
            Raw API response: the full PROFILE envelope
            ({"meta": {...}, "data": {...}}), not the pause.

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If no field is supplied, ``days`` is
                invalid, ``schedule`` is a bare id, or it cannot be resolved
                to a scheduled pause's URL
            EeroNotFoundException: If the profile has no pause at that URL
            EeroAPIException: If the API returns an error, or the current
                pause lacks a field (name, days, start, end, enabled) that the
                caller did not supply; raised before any PUT is sent

        .. warning::
            Live-verified 2026-12-01: a PUT with ``name``, ``days``, ``start``
            and ``end`` and no ``enabled`` renamed the pause and reset
            ``enabled`` to true; a PUT with only ``name`` was refused with
            400. A PUT carrying all five fields including ``enabled``, which
            is what this method sends, has not been sent live, so it still
            logs `warn_uncharacterised_write`.

            The read-modify-write is not atomic: a change made by someone
            else between the read and the write is overwritten. Never retry
            a failed write in a loop.
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        changes: Dict[str, Any] = {}
        if name is not None:
            changes["name"] = name
        if days is not None:
            changes["days"] = _normalise_days(days)
        if start is not None:
            changes["start"] = start
        if end is not None:
            changes["end"] = end
        if enabled is not None:
            changes["enabled"] = enabled

        if not changes:
            raise EeroValidationException(
                "schedule",
                "at least one of name, days, start, end, enabled must be supplied",
            )

        url = _resolve_schedule_url(schedule)
        wanted_ids = require_family_path(url, _SCHEDULE_FAMILY, field="schedule")
        profile_url = url.rstrip("/").rsplit("/schedules/", 1)[0]

        _LOGGER.debug("Reading schedules before updating %s", url)
        profile_response = await self.get(profile_url, auth_token=auth_token)
        wanted = _path_of(url)
        current = next(
            (
                item
                for item in _schedule_list(profile_response)
                if isinstance(item, Mapping) and _ids_of(item.get("url")) == wanted_ids
            ),
            None,
        )
        if current is None:
            raise EeroNotFoundException("schedule", wanted)

        # A None current value counts as missing; it is never sent back.
        payload: Dict[str, Any] = {
            key: current[key] for key in _UPDATE_FIELDS if current.get(key) is not None
        }
        payload.update(changes)
        if "days" in payload:
            payload["days"] = _normalise_days(payload["days"])
        missing = [key for key in _UPDATE_FIELDS if key not in payload]
        if missing:
            raise EeroAPIException(
                None,
                f"cannot update {wanted}: the current schedule has no "
                f"{', '.join(missing)} and none was supplied; the PUT replaces the "
                "whole schedule, so no request was sent",
            )

        warn_uncharacterised_write(_LOGGER, "update_schedule")
        _LOGGER.debug("Updating schedule at %s: %s", url, sorted(changes))
        return await self.put(url, auth_token=auth_token, json=payload)

    async def delete_schedule(self, schedule: Any) -> Dict[str, Any]:
        """Delete a scheduled pause via its own URL - returns raw Eero API response.

        Args:
            schedule: The pause's own path or absolute URL, or its cached
                envelope. A bare id is rejected: this method is not given
                the network and profile the pause lives under.

        Returns:
            Raw API response: {"meta": {...}, ...}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``schedule`` is a bare id, or cannot
                be resolved to a scheduled pause's URL
            EeroAPIException: If the API returns an error

        .. note::
            Live-verified 2026-12-01: a DELETE on a pause's own URL returned
            2xx and the profile's ``schedule`` array was empty on read-back.
        """
        auth_token = await self._auth_api.get_auth_token()
        if not auth_token:
            raise EeroAuthenticationException("Not authenticated")

        url = _resolve_schedule_url(schedule)
        _LOGGER.debug("Deleting schedule at %s", url)
        return await self.delete(url, auth_token=auth_token)

    async def clear_profile_schedule(
        self,
        network: str,
        profile: str,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Delete every scheduled pause currently set on a profile.

        Issues one read (`get_schedules`, i.e. a GET of the profile)
        followed by one DELETE per existing pause -- N deletes for N pauses.
        Each DELETE is live-verified (see `delete_schedule`). This is never retried;
        a pause that fails to delete is left in place and its response
        (or the raised exception) is not swallowed.

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            parent: The profile's own cached envelope, if the caller has one.

        Returns:
            A list of the raw API responses from each DELETE, in the order
            the pauses were read.

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroValidationException: If ``parent`` is not the profile's own
                envelope (its ``url`` is not a profile path)
            EeroAPIException: If the API returns an error for the read, or
                for any individual delete (raised immediately, aborting any
                remaining deletes).
        """
        schedules_response = await self.get_schedules(network, profile, parent=parent)
        data = schedules_response.get("data", schedules_response)
        pauses = data if isinstance(data, list) else []

        _LOGGER.debug(
            "Clearing %d schedule(s) for profile %s (%d individual deletes)",
            len(pauses),
            profile,
            len(pauses),
        )

        results: List[Dict[str, Any]] = []
        for pause in pauses:
            results.append(await self.delete_schedule(pause))
        return results

    async def enable_bedtime(
        self,
        network: str,
        profile: str,
        start_time: str,
        end_time: str,
        days: Optional[List[str]] = None,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a single bedtime scheduled pause for a profile.

        Built on `create_schedule` (one pause), rather than writing a
        ``schedule`` array onto the profile.

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            start_time: Time to start blocking (``HH:MM``, e.g. ``"21:00"``).
            end_time: Time to end blocking (``HH:MM``, e.g. ``"07:00"``).
            days: Days to apply (any case). Defaults to all seven days.
            parent: The profile's own cached envelope, if the caller has one.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}

        Raises:
            EeroAuthenticationException: If not authenticated
            EeroAPIException: If the API returns an error
        """
        resolved_days: List[str] = list(days) if days is not None else list(ALL_DAYS)

        _LOGGER.debug(
            "Enabling bedtime for profile %s: %s - %s on %s",
            profile,
            start_time,
            end_time,
            resolved_days,
        )

        return await self.create_schedule(
            network,
            profile,
            name="Bedtime",
            days=resolved_days,
            start=start_time,
            end=end_time,
            enabled=True,
            parent=parent,
        )

    async def set_weekday_bedtime(
        self,
        network: str,
        profile: str,
        start_time: str,
        end_time: str,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Set bedtime for weekdays only (Monday-Friday).

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            start_time: Time to start blocking (``HH:MM``).
            end_time: Time to end blocking (``HH:MM``).
            parent: The profile's own cached envelope, if the caller has one.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        return await self.enable_bedtime(
            network, profile, start_time, end_time, list(WEEKDAYS), parent=parent
        )

    async def set_weekend_bedtime(
        self,
        network: str,
        profile: str,
        start_time: str,
        end_time: str,
        *,
        parent: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Set bedtime for weekends only (Saturday-Sunday).

        Args:
            network: ID of the network the profile belongs to.
            profile: The profile's bare ID, path, or absolute URL.
            start_time: Time to start blocking (``HH:MM``).
            end_time: Time to end blocking (``HH:MM``).
            parent: The profile's own cached envelope, if the caller has one.

        Returns:
            Raw API response: {"meta": {...}, "data": {...}}
        """
        return await self.enable_bedtime(
            network, profile, start_time, end_time, list(WEEKEND), parent=parent
        )
