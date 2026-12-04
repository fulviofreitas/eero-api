---
title: Error catalog
description: Reference for the eero-api error catalog, covering the ErrorGroup enum, every API error string in each of its 11 groups, classify_error_code(), and exception_for_error().
---

Use `classify_error_code()` to find which group an API error string belongs to, and `exception_for_error()` to build the exception that the SDK raises for an error response. Both functions only classify and build. They never raise and never send a request.

```python
from eero import ErrorGroup, classify_error_code, exception_for_error
```

When the API rejects a request, it returns an error envelope:

```python
{"meta": {"code": 404, "error": "error.network.not.found"}}
```

The `meta.error` value comes from a closed set of dot-separated strings. The SDK keeps this set as a catalog and sorts every string into one of 11 groups. It uses the group and the HTTP status to choose the exception class. Some error responses omit `meta.error`, or contain a free-text sentence instead. The SDK treats both cases as unrecognized.

## ErrorGroup

```python
class ErrorGroup(str, Enum)
```

A group of catalog error strings that share an SDK exception class. `ErrorGroup` is a `str` enum, so `ErrorGroup.SESSION == "session"` is `True`.

| Member | Value | Strings | Exception the transport raises | Meaning |
|---|---|---:|---|---|
| `SESSION` | `"session"` | 3 | `EeroAuthenticationException` (401) | The session is expired, invalid, or revoked. When the refresh endpoint returns one of these strings, the SDK clears stored credentials. On an ordinary call, the SDK raises the exception and keeps credentials. |
| `SESSION_REFRESH` | `"session_refresh"` | 1 | `EeroAuthenticationException`, only if the refresh fails | The server asks the client to refresh the session. On a domain request, the SDK refreshes the session once and replays the request. This string never causes the SDK to clear credentials. |
| `VERIFICATION` | `"verification"` | 9 | `EeroAuthenticationException` (401) | The account is in the middle of verification, or can't finish login. Causes include a wrong, expired, or blocked verification code, and too many resend requests. These strings never cause the SDK to clear credentials. |
| `ACCESS_DENIED` | `"access_denied"` | 1 | `EeroAccessDeniedException` (403) | The caller is authenticated but not permitted. This isn't an authentication error. |
| `NOT_FOUND` | `"not_found"` | 3 | `EeroNotFoundException` (404) | The resource doesn't exist. The HTTP status decides the class: a 404 without one of these strings is also `EeroNotFoundException`. |
| `RATE_LIMIT` | `"rate_limit"` | 1 | `EeroRateLimitException` (any status except 401) | Too many requests. Every HTTP 429 is also a rate limit. |
| `VALIDATION` | `"validation"` | 9 | `EeroValidationException` (400) | The server rejected a form field or value. `field` is `"request"`, and `envelope` holds the details. |
| `PREMIUM` | `"premium"` | 2 | `EeroPremiumRequiredException` (any status except 401) | The feature needs an Eero Plus subscription. |
| `FEATURE_UNAVAILABLE` | `"feature_unavailable"` | 8 | `EeroFeatureUnavailableException` (any status except 401) | The feature isn't available on this eero or network, for example because an eero is offline, not capable, or deactivated. |
| `CLIENT_BLOCKED` | `"client_blocked"` | 1 | `EeroClientBlockedException` (any status except 401) | The API refuses this client version. |
| `DOMAIN` | `"domain"` | 33 | `EeroAPIException` | Errors specific to one operation, such as reservations, forwards, invites, transfers, and payments. These stay generic, so branch on `error_code`. |

`PREMIUM`, `FEATURE_UNAVAILABLE`, `CLIENT_BLOCKED`, and `RATE_LIMIT` choose their class on any HTTP status except 401. The other groups take effect only with the matching status. For example, `error.network.not.found` on a 400 response raises `EeroAPIException`.

### Strings in each group

| Group | Strings |
|---|---|
| `SESSION` | `error.session.expired`, `error.session.invalid`, `error.session.revoked` |
| `SESSION_REFRESH` | `error.session.refresh` |
| `VERIFICATION` | `error.verification.required`, `error.verification.invalid`, `error.verification.expired`, `error.verification.failure`, `error.verification.blocked`, `error.login.unknown`, `error.login.blocked`, `error.too.many.resends`, `error.email.unverified` |
| `ACCESS_DENIED` | `error.access.denied` |
| `NOT_FOUND` | `error.network.not.found`, `error.eero.no_serial_found`, `error.software_keys.not_found` |
| `RATE_LIMIT` | `error.rate.limit` |
| `VALIDATION` | `error.form.errors`, `error.form.email.unavailable`, `error.form.phone.unavailable`, `error.form.email.malformed`, `error.form.phone.malformed`, `error.invites.format.faulty`, `error.invalid.user.role`, `error.reservation.ip.invalid`, `error.network.multistaticipv2.wan_ip_not_in_range` |
| `PREMIUM` | `error.premium.user_not_subscribed`, `error.partner.unavailable` |
| `FEATURE_UNAVAILABLE` | `error.eero.offline`, `error.network.unavailable`, `error.eero.not.capable`, `error.eero.deactivated`, `error.eero.owned_by_organization`, `error.eero.wifibackup.as.gateway`, `error.eero.already.owned`, `error.eero.needs.reset` |
| `CLIENT_BLOCKED` | `error.app.version.blocked` |
| `DOMAIN` | `error.reservation.failed`, `error.assignment.ip.unavailable`, `error.assignment.port.unavailable`, `error.forward.failed`, `error.backup.access.point.ssid.already.exists`, `error.backup.access.point.ssid.conflict`, `error.max.number.of.backup.access.points.reached`, `error.invite.status.accepted`, `error.invite.status.rejected`, `error.invite.status.revoked`, `error.invite.status.expired`, `error.max.admins.reached`, `error.public_static_ip.reservation.error`, `error.network.transfer.recipient.unverified_phone`, `error.network.transfer.recipient.unverified_email`, `error.network.transfer.recipient.mismatched_phone`, `error.network.transfer.recipient.mismatched_email`, `error.network.transfer.recipient.ambiguous`, `error.user.amazon_login.exists`, `error.user.amazon_login.email.unavailable`, `error.software_keys.already_used`, `error.stripe.card.incorrect_number`, `error.stripe.card.expired`, `error.stripe.card.incorrect_cvc`, `error.stripe.card.incorrect_zip`, `error.stripe.card.declined`, `error.stripe.card.processing_error`, `error.stripe.coupon.inappropriate`, `error.stripe.coupon.invalid`, `error.stripe.coupon.missing`, `encryptme.error.email.exists`, `encryptme.error.email.invalid`, `encryptme.error.creation.failed` |

The same sets are available from `eero.errors` as `FrozenSet[str]` constants: `SESSION_ERRORS`, `SESSION_REFRESH_ERRORS`, `VERIFICATION_ERRORS`, `ACCESS_DENIED_ERRORS`, `NOT_FOUND_ERRORS`, `RATE_LIMIT_ERRORS`, `VALIDATION_ERRORS`, `PREMIUM_ERRORS`, `FEATURE_UNAVAILABLE_ERRORS`, `CLIENT_BLOCKED_ERRORS`, and `DOMAIN_ERRORS`. They aren't in `eero.__all__`.

## classify_error_code

```python
classify_error_code(error_code: Optional[str]) -> Optional[ErrorGroup]
```

Returns the catalog group for an API error string, usually the value of `envelope["meta"]["error"]`.

| Name | Type | Default | Description |
|---|---|---|---|
| `error_code` | `Optional[str]` | Required | The error string to classify. |

- **Matching**: ignores case and surrounding whitespace, the same way the transport matches.
- **Returns** the `ErrorGroup` member that contains the string.
- **Returns** `None` when `error_code` is `None` or empty, or isn't in the catalog. Examples are a free-text sentence or a string that the SDK doesn't recognize yet.

```python
from eero import ErrorGroup, classify_error_code

classify_error_code("error.session.expired")      # ErrorGroup.SESSION
classify_error_code("  Error.Rate.Limit ")        # ErrorGroup.RATE_LIMIT
classify_error_code("Something went wrong")       # None (free text)
classify_error_code(None)                         # None
```

## exception_for_error

```python
exception_for_error(
    status_code: int,
    *,
    envelope: Optional[Dict[str, Any]],
    error_code: Optional[str],
    retry_after: Optional[float] = None,
) -> EeroException
```

Chooses and builds the SDK exception for an API response that isn't 2xx or 3xx, and **returns** it without raising it. The transport calls this function for every error response. It's the only place where the SDK classifies errors.

| Name | Type | Default | Description |
|---|---|---|---|
| `status_code` | `int` | Required | The HTTP status of the response. |
| `envelope` | `Optional[Dict[str, Any]]` | Required, keyword-only | The parsed response body, or `None`. The function attaches it to the exception unchanged. |
| `error_code` | `Optional[str]` | Required, keyword-only | The value of `envelope["meta"]["error"]`, or `None`. The function attaches it unchanged. Only the message uses the normalized form. |
| `retry_after` | `Optional[float]` | `None` | Seconds from a `Retry-After` header. The function uses it only when the result is an `EeroRateLimitException`, and ignores it otherwise. |

The function applies four rules in this order. The first rule that matches wins.

1. **HTTP 401** always produces `EeroAuthenticationException`, whatever `meta.error` contains.
2. A string in `PREMIUM`, `FEATURE_UNAVAILABLE`, `CLIENT_BLOCKED`, or `RATE_LIMIT` produces that group's class, **on any status**.
3. The HTTP status decides:
   - 403 with `error.access.denied` produces `EeroAccessDeniedException`.
   - 404 produces `EeroNotFoundException`.
   - 429 produces `EeroRateLimitException`.
   - 400 with a `VALIDATION` string produces `EeroValidationException`.
4. Anything else produces `EeroAPIException`. This includes every `DOMAIN` string, every unrecognized or free-text string, a 403 or 400 that didn't match rule 3, and every 5xx.

**Returns** an unraised `EeroException` subclass with these properties:

- **Message**: the normalized catalog string when `error_code` is recognized, and `unrecognised error string` otherwise. The message never contains the response body. `EeroAPIException` and its subclasses add the prefix `API error <status>: `.
- **`envelope` and `error_code`**: always set.
- **`status_code`**: set on `EeroAuthenticationException`, `EeroRateLimitException`, and every `EeroAPIException` subclass.
- **`retry_after`**: set on `EeroRateLimitException` only.

### Examples

These envelopes are placeholders with the same shape as the API's error bodies.

```python
from eero import (
    EeroAuthenticationException,
    EeroNotFoundException,
    EeroPremiumRequiredException,
    EeroRateLimitException,
    EeroValidationException,
    exception_for_error,
)

# 404: the status decides
env = {"meta": {"code": 404, "error": "error.network.not.found"}}
exc = exception_for_error(404, envelope=env, error_code="error.network.not.found")
assert isinstance(exc, EeroNotFoundException)
str(exc)               # 'API error 404: error.network.not.found'
exc.resource_type      # None (the transport has no resource context)

# A premium string wins over the 403 status
env = {"meta": {"code": 403, "error": "error.premium.user_not_subscribed"}}
exc = exception_for_error(403, envelope=env, error_code="error.premium.user_not_subscribed")
assert isinstance(exc, EeroPremiumRequiredException)
exc.status_code        # 403

# 401 always wins, even with a rate-limit string
env = {"meta": {"code": 401, "error": "error.rate.limit"}}
exc = exception_for_error(401, envelope=env, error_code="error.rate.limit")
assert isinstance(exc, EeroAuthenticationException)

# 429 with no body; retry_after is passed through
exc = exception_for_error(429, envelope=None, error_code=None, retry_after=30.0)
assert isinstance(exc, EeroRateLimitException)
str(exc)               # 'unrecognised error string'
exc.retry_after        # 30.0

# 400 with a validation string
env = {"meta": {"code": 400, "error": "error.form.errors"}}
exc = exception_for_error(400, envelope=env, error_code="error.form.errors")
assert isinstance(exc, EeroValidationException)
exc.field              # 'request'
```

Because the function builds an exception without raising it, you can use it to test your own error handlers without sending a request. Raise the result yourself:

```python
raise exception_for_error(404, envelope=None, error_code=None)
```

## Related

- [Exceptions](/reference/exceptions/): the exception classes, their attributes, and transport failures.
- [Error handling](/guides/error-handling/): patterns for catching errors, retrying reads, and branching on `error_code`.
- `eero.errors.message_for_error_code(error_code: Optional[str]) -> str`: builds the message text described under [`exception_for_error()`](#exception_for_error). You can import it, but it isn't in `eero.__all__`.
