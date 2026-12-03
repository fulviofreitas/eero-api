"""Day-name handling shared by the schedule and power-saving APIs.

The eero API refuses lowercase and abbreviated day names (``"mon"``,
``"monday"``) with a validation error and accepts only the capitalised full
names (``"Monday"``). Live-verified 2026-12-01 for profile schedules and
2026-12-03 for power-saving schedules.
"""

from typing import Any, List, Sequence

from ..exceptions import EeroValidationException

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
