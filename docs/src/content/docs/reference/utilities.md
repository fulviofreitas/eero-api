---
title: Utilities
description: Reference for the eero-api helpers that turn IDs and API links into validated absolute URLs, the secure-logging helpers that redact sensitive fields, and the user-relevant constants in eero.const.
---

Use the URL and ID helpers when you work with API links yourself, and the secure-logging helpers when you log API data from your own code. All of them are synchronous.

```python
from eero import (
    id_from_url, join_api_path, resolve_link, resource_url, self_url, sub_resource_url,
    get_secure_logger, SecureLoggerAdapter, redact_sensitive,
)
```

## URL and ID helpers

API responses link to related resources with host-relative paths. Examples are a resource's own `url` field, and the `resources` object on a network envelope, which holds links such as `eeros`, `devices`, and `guestnetwork`. These helpers turn IDs and such paths into absolute URLs on the API host, `https://api-user.e2ro.com`.

Domain methods use the same helpers internally. You need them only when you work with links yourself, for example with the [transport methods](/reference/eero-api/#inherited-transport-methods).

- The helpers make no network calls.
- They never modify the envelope that you pass in.
- Every validation failure raises [`EeroValidationException`](/reference/exceptions/#eerovalidationexception).

### id_from_url

```python
id_from_url(id_or_url: str) -> str
```

Returns the last path segment of an API URL or path.

| Name | Type | Default | Description |
|---|---|---|---|
| `id_or_url` | `str` | Required | An API URL, a host-relative path, or a bare ID. |

- **Returns** the last path segment. A bare ID is returned unchanged, and a trailing slash is ignored.
- **Raises** `EeroValidationException` when `id_or_url` is empty or not a string. The function doesn't validate the result in any other way.

```python
from eero import id_from_url

id_from_url("/2.2/networks/YOUR-NETWORK-ID")                          # 'YOUR-NETWORK-ID'
id_from_url("/2.2/networks/YOUR-NETWORK-ID/profiles/YOUR-PROFILE-ID/") # 'YOUR-PROFILE-ID'
id_from_url("YOUR-NETWORK-ID")                                        # 'YOUR-NETWORK-ID'
id_from_url("")                                                       # raises EeroValidationException
```

### join_api_path

```python
join_api_path(path: str) -> str
```

Joins a host-relative API path onto the API host.

| Name | Type | Default | Description |
|---|---|---|---|
| `path` | `str` | Required | A host-relative API path. A version prefix in `path` is kept. |

- **Returns** the absolute URL.
- **Raises** `EeroValidationException` when `path` is empty or not a string. The function doesn't validate `path` in any other way.

```python
from eero import join_api_path

join_api_path("/2.2/networks/YOUR-NETWORK-ID/eeros")
# 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID/eeros'
```

### resolve_link

```python
resolve_link(parent: Mapping[str, Any], name: str) -> Optional[str]
```

Reads `parent["resources"][name]` and returns it as an absolute URL.

| Name | Type | Default | Description |
|---|---|---|---|
| `parent` | `Mapping[str, Any]` | Required | A full envelope, or its `data` object. A mapping counts as a full envelope only when it has both a `meta` key and a dictionary `data` value. Any other mapping is read as the `data` object. |
| `name` | `str` | Required | The link name in the `resources` object, such as `"eeros"`. |

- **Returns** the absolute URL, or `None` when there's no `resources` object or no link with that name.
- **Raises** `EeroValidationException` when the link isn't a clean host-relative path. That covers a link with a scheme or `//` authority, a query or fragment, a `.` or `..` segment, a percent-encoded dot, or whitespace or control characters.

```python
from eero import resolve_link, self_url

network = {
    "meta": {"code": 200},
    "data": {
        "url": "/2.2/networks/YOUR-NETWORK-ID",
        "resources": {"eeros": "/2.2/networks/YOUR-NETWORK-ID/eeros"},
    },
}

resolve_link(network, "eeros")    # 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID/eeros'
resolve_link(network, "missing")  # None
self_url(network)                 # 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID'
```

### self_url

```python
self_url(parent: Mapping[str, Any]) -> Optional[str]
```

Returns the envelope's own `url` field as an absolute URL.

| Name | Type | Default | Description |
|---|---|---|---|
| `parent` | `Mapping[str, Any]` | Required | A full envelope, or its `data` object, interpreted the same way as in `resolve_link()`. |

- **Returns** the absolute URL, or `None` when there's no `url` field.
- **Raises** `EeroValidationException` under the same conditions as `resolve_link()`.

For an example, see [`resolve_link`](#resolve_link).

### resource_url

```python
resource_url(id_or_url: str, template: str, *, version: str = '2.2') -> str
```

Builds a validated absolute URL from a bare ID, a host-relative path, or an absolute URL.

| Name | Type | Default | Description |
|---|---|---|---|
| `id_or_url` | `str` | Required | A bare ID, a host-relative path, or an absolute URL. |
| `template` | `str` | Required | A path template with exactly one `{id}` placeholder, such as `"networks/{id}"` or `"networks/{id}/settings"`. |
| `version` | `str` | `'2.2'` | Keyword-only. The API version segment used when `id_or_url` is a bare ID. |

The function handles the two kinds of input differently:

- **Bare ID**: the function substitutes the ID into `template` and places the result under `version`. The ID must be a single path segment. It must start with a letter or digit, contain only letters, digits, `.`, `_`, `:`, and `-`, and not contain `..`.
- **Path or absolute URL**: the function treats the value as the parent resource. It appends any text that follows `{id}` in the template, and keeps the version segment of the value.
  - An absolute URL must be on the API origin: the same scheme, host, and port, and no user information.
  - When the template starts with a resource family, which is the text before `{id}` such as `networks`, the path must be exactly `/<version>/<family>/<id>`. As a result, an ID that belongs to another family can't be redirected to this endpoint.

**Raises** `EeroValidationException` when any of these checks fails, or when `template` doesn't contain exactly one `{id}`.

```python
from eero import resource_url

resource_url("YOUR-NETWORK-ID", "networks/{id}")
# 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID'

resource_url("YOUR-NETWORK-ID", "networks/{id}/settings", version="2.3")
# 'https://api-user.e2ro.com/2.3/networks/YOUR-NETWORK-ID/settings'

resource_url("/2.3/networks/YOUR-NETWORK-ID", "networks/{id}/settings")
# 'https://api-user.e2ro.com/2.3/networks/YOUR-NETWORK-ID/settings'   (the path's own version is kept)

resource_url("/2.2/eeros/YOUR-EERO-ID", "networks/{id}")          # raises: wrong family
resource_url("https://example.com/2.2/networks/1", "networks/{id}")  # raises: not the API host
```

### sub_resource_url

```python
sub_resource_url(id_or_url: str, template: str, *, link: str, parent: Optional[Mapping[str, Any]] = None, version: str = '2.2') -> str
```

Resolves the URL of a sub-resource, such as a network's `settings`.

| Name | Type | Default | Description |
|---|---|---|---|
| `id_or_url` | `str` | Required | A bare ID, a host-relative path, or an absolute URL, as for `resource_url()`. |
| `template` | `str` | Required | A path template with exactly one `{id}` placeholder. |
| `link` | `str` | Required | Keyword-only. The link name to look for in `parent`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Keyword-only. The parent envelope, or its `data` object. |
| `version` | `str` | `'2.2'` | Keyword-only. The API version segment used when the function builds the URL from a bare ID. |

The function resolves the URL in this order:

1. If you pass `parent` and it has a link named `link`, the function returns that published link, with the version that the API put on it.
2. Otherwise, the function builds the URL from `id_or_url` and `template`, exactly as `resource_url()` does.

```python
from eero import sub_resource_url

network = {
    "meta": {"code": 200},
    "data": {"resources": {"settings": "/2.2/networks/YOUR-NETWORK-ID/settings"}},
}

sub_resource_url("YOUR-NETWORK-ID", "networks/{id}/settings", link="settings", parent=network)
# 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID/settings'   (from the parent's link)

sub_resource_url("YOUR-NETWORK-ID", "networks/{id}/settings", link="settings")
# 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID/settings'   (built from the template)
```

## Secure logging

The SDK's modules log through loggers named after the module: `eero.client` and `eero.api.<module>`. Most of them redact sensitive values. `eero.client` and a few domain modules use plain standard-library loggers. You can use the same redaction helpers in your own code. For configuration advice and the list of modules that don't redact, see [Logging and redaction](/guides/logging-and-redaction/).

:::caution[Redaction is based on mapping keys]
Redaction inspects **mapping keys** only: a dictionary passed as a log argument, a dictionary used as the message, and the `extra` dictionary. It never inspects a plain string. In `log.debug("token=%s", token)`, the bare string `token` is logged unchanged, so pass a dictionary instead, such as `{"token": token}`.

A key matches a pattern when it contains the pattern as a substring, ignoring case. For example, `"mac"` also matches `machine_id`.
:::

The 26 default patterns, in `eero.logging.DEFAULT_SENSITIVE_PATTERNS`, are `token`, `password`, `passwd`, `secret`, `key`, `credential`, `session_id`, `session`, `cookie`, `auth`, `api_key`, `apikey`, `access_token`, `refresh_token`, `user_token`, `bearer`, `authorization`, `private`, `login`, `email`, `phone`, `sms`, `serial`, `mac`, `mac_address`, and `ssid`.

The helpers redact values as follows:

| Value | Redacted as |
|---|---|
| A value under a **credential** key: `token`, `password`, `passwd`, `secret`, `key`, `credential`, `session_id`, `session`, `cookie`, `auth`, `api_key`, `apikey`, `access_token`, `refresh_token`, `user_token`, `bearer`, `authorization`, or `private` | `[REDACTED:<n>chars]`. Only the length is shown, whatever the value of `visible_chars`. |
| A value under an **identifier** key: `login`, `email`, `phone`, `sms`, `serial`, `mac`, `mac_address`, or `ssid` | The first `visible_chars` characters, then `...[REDACTED:<n>chars]`. When the value is no longer than `visible_chars`, only the length is shown. |
| `None`, a `bool`, a number, or an empty string under a sensitive key | `[NONE]`, `[REDACTED:bool]`, `[REDACTED:number]`, or `[EMPTY]` |
| Nested mappings, lists, and tuples | Processed recursively. A container more than 16 levels deep, or part of a reference cycle, becomes `[REDACTED:cyclic-or-too-deep]`. |

### get_secure_logger

```python
get_secure_logger(name: str, sensitive_patterns: Optional[FrozenSet[str]] = None, visible_chars: int = 4) -> SecureLoggerAdapter
```

Returns a `SecureLoggerAdapter` around `logging.getLogger(name)`. Use it in place of `logging.getLogger()`.

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | Required | The logger name. |
| `sensitive_patterns` | `Optional[FrozenSet[str]]` | `None` | The key patterns to redact. `None` or an empty set means the default patterns. |
| `visible_chars` | `int` | `4` | How many leading characters of an identifier value stay visible. |

- **Returns** a `SecureLoggerAdapter`. The function caches results, so the same arguments return the same adapter instance.

```python
import logging
from eero import get_secure_logger

logging.basicConfig(level=logging.DEBUG)
log = get_secure_logger("myapp")

log.debug("login: %s", {"user_token": "YOUR-SESSION-TOKEN", "email": "you@example.com", "name": "Home"})
# DEBUG:myapp:login: {'user_token': '[REDACTED:18chars]', 'email': 'you@...[REDACTED:15chars]', 'name': 'Home'}
```

### SecureLoggerAdapter

```python
SecureLoggerAdapter(logger: logging.Logger, extra: Optional[Dict[str, Any]] = None, sensitive_patterns: FrozenSet[str] = DEFAULT_SENSITIVE_PATTERNS, visible_chars: int = 4) -> None
```

A `logging.LoggerAdapter` that redacts the message object, every positional argument, and the merged `extra`. The merged `extra` is the adapter's own `extra` plus the call's `extra`, and the call's keys take priority.

| Name | Type | Default | Description |
|---|---|---|---|
| `logger` | `logging.Logger` | Required | The logger to wrap. |
| `extra` | `Optional[Dict[str, Any]]` | `None` | Context to add to every record. |
| `sensitive_patterns` | `FrozenSet[str]` | `DEFAULT_SENSITIVE_PATTERNS` | The key patterns to redact. |
| `visible_chars` | `int` | `4` | How many leading characters of an identifier value stay visible. |

All the level methods (`debug`, `info`, `warning`, `error`, `critical`, and `exception`) go through `log()`:

```python
log(level: int, msg: Any, *args: Any, **kwargs: Any) -> None
process(msg: Any, kwargs: MutableMapping[str, Any]) -> Tuple[Any, MutableMapping[str, Any]]
```

- When the level is disabled, `log()` returns before it does any redaction.
- `log()` honors a `stacklevel` keyword, so records are attributed to your code, not to the adapter.

### redact_sensitive

```python
redact_sensitive(value: Any, patterns: FrozenSet[str] = DEFAULT_SENSITIVE_PATTERNS, visible_chars: int = 4) -> Any
```

Returns a redacted copy of `value`. It never modifies the argument.

| Name | Type | Default | Description |
|---|---|---|---|
| `value` | `Any` | Required | The value to redact. |
| `patterns` | `FrozenSet[str]` | `DEFAULT_SENSITIVE_PATTERNS` | The key patterns to redact. |
| `visible_chars` | `int` | `4` | How many leading characters of an identifier value stay visible. |

- **Returns** mappings as plain `dict` objects. Lists and tuples keep their type.
- **Returns** any other value, including a string, unchanged.

```python
from eero import redact_sensitive

redact_sensitive({"mac": "00:00:5e:00:53:01", "ip": "192.0.2.10"})
# {'mac': '00:0...[REDACTED:17chars]', 'ip': '192.0.2.10'}
```

### add_sensitive_pattern

```python
from eero.logging import add_sensitive_pattern   # not in eero.__all__

add_sensitive_pattern(pattern: str) -> FrozenSet[str]
```

Returns a **new** set that contains the default patterns plus `pattern`, lowercased.

| Name | Type | Default | Description |
|---|---|---|---|
| `pattern` | `str` | Required | The key substring to add. |

The function doesn't change the global default. Pass the result to `get_secure_logger(..., sensitive_patterns=...)` or `redact_sensitive(..., patterns=...)`.

## eero.const

You can import `eero.const`, but it isn't in `eero.__all__`. These are the constants that most callers need:

| Constant | Value | Use |
|---|---|---|
| `DEFAULT_USER_AGENT` | `'eero-ios/2026.8.1 (iPhone; iOS 18.5)'` | The `User-Agent` that the SDK sends when `user_agent=None`. The cloud decides which capabilities to advertise from this string. |
| `LEGACY_USER_AGENT` | `'eero/3.0 (iPhone; iOS 17.0)'` | The previous default. Pass it as `user_agent=` to get the older, lower-capability behavior. |
| `DEFAULT_ACCEPT_LANGUAGE` | `'en-US'` | The default `X-Accept-Language` value. |
| `MAX_RESPONSE_BYTES` | `10485760` (10 MiB) | A response body larger than this raises `EeroAPIException`. |
| `API_HOST` | `'https://api-user.e2ro.com'` | The API origin. The SDK sends session credentials only to this origin. |
| `API_VERSION`, `API_VERSION_DEFAULT` | `'2.2'` | The default API version. `API_VERSION` is an alias kept for compatibility. |
| `API_ENDPOINT` | `'https://api-user.e2ro.com/2.2'` | The base URL that relative transport URLs resolve against. |
| `API_VERSION_DEVICE_WRITES` | `'2.3'` | The version used for device writes. |
| `API_VERSION_MULTISTATICIP`, `API_VERSION_SECONDARY_WAN` | `'2.3'` | The versions used by the multi-static-IP and secondary-WAN families. |
| `GET_RETRY_DELAY_SECONDS` | `0.5` | The fixed delay between GET retries. |
| `CACHE_TIMEOUT` | `60` | Defined, but **not used**. `EeroClient` takes its TTL only from its own `cache_timeout` argument, which defaults to `60`. |

`eero.const` also defines endpoint URLs (`LOGIN_ENDPOINT`, `LOGIN_VERIFY_ENDPOINT`, `LOGIN_RESEND_ENDPOINT`, `LOGIN_REFRESH_ENDPOINT`, `LOGOUT_ENDPOINT`, `ACCOUNT_ENDPOINT`, and `DEVICE_UPDATE_ENDPOINT`), the helper `api_endpoint(version: str) -> str`, and a few internal values that the SDK uses itself.

## Related

- [EeroAPI transport methods](/reference/eero-api/#inherited-transport-methods): where you use the URL helpers.
- [Logging and redaction](/guides/logging-and-redaction/): how to configure SDK logging safely.
- [Client options](/configuration/client-options/): when to change `user_agent`.
