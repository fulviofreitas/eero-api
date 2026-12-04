---
title: Utilities
description: Reference for the eero-api URL and ID helpers, the secure-logging helpers that redact sensitive fields, and the user-relevant constants in eero.const.
---

```python
from eero import (
    id_from_url, join_api_path, resolve_link, resource_url, self_url, sub_resource_url,
    get_secure_logger, SecureLoggerAdapter, redact_sensitive,
)
```

## URL and ID helpers

API responses link to related resources with host-relative paths. Examples are a resource's own `url`, and the `resources` object on a network envelope that holds links such as `eeros`, `devices` and `guestnetwork`. These helpers turn IDs and such paths into absolute URLs on the API host, `https://api-user.e2ro.com`. Domain methods use the same helpers internally. You need them only when you work with links yourself, for example with the [transport methods](/reference/eero-api/#inherited-transport-methods).

The helpers make no network calls, and they never modify the envelope you pass in. Any validation failure raises [`EeroValidationException`](/reference/exceptions/#eerovalidationexception).

### id_from_url

```python
id_from_url(id_or_url: str) -> str
```

Returns the last path segment of an API URL or path. A bare ID is returned unchanged, and a trailing slash is ignored. Apart from rejecting an empty string or a non-string, the function does **not** validate the result.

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

Joins a host-relative API path onto the API host. Any version prefix already in `path` is kept. It raises when `path` is empty or not a string, and performs no other validation.

```python
from eero import join_api_path

join_api_path("/2.2/networks/YOUR-NETWORK-ID/eeros")
# 'https://api-user.e2ro.com/2.2/networks/YOUR-NETWORK-ID/eeros'
```

### resolve_link

```python
resolve_link(parent: Mapping[str, Any], name: str) -> Optional[str]
```

Reads `parent["resources"][name]` and returns it as an absolute URL. `parent` can be a full envelope or just its `data` object. A mapping counts as a full envelope only when it has both a `meta` key and a dict `data`; any other mapping is read as the `data` object itself.

- Returns `None` when there is no `resources` object or no link with that name.
- Raises `EeroValidationException` when the link is not a clean host-relative path. That covers a link with a scheme or `//` authority, a query or fragment, a `.` or `..` segment, a percent-encoded dot, or whitespace or control characters.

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

Returns the envelope's own `url` field as an absolute URL, or `None` when there is no `url` field. Like `resolve_link`, it accepts a full envelope or its `data` object, and validates the path the same way.

### resource_url

```python
resource_url(id_or_url: str, template: str, *, version: str = '2.2') -> str
```

Builds a validated absolute URL from any of three inputs: a bare ID, a host-relative path, or an absolute URL.

`template` must contain exactly one `{id}` placeholder, for example `"networks/{id}"` or `"networks/{id}/settings"`.

- **Bare ID.** The ID is substituted into `template`, which is placed under `version`. The ID must be a single path segment: it must start with a letter or digit, may contain only letters, digits, `.`, `_`, `:` and `-`, and must not contain `..`.
- **Path or absolute URL.** The value is taken to identify the parent resource. Any text after `{id}` in the template is appended to it, and the version segment of the value is kept.
  - An absolute URL must be on the API origin: the same scheme, host and port, and no userinfo.
  - When the template starts with a resource family (the text before `{id}`, such as `networks`), the path must be exactly `/<version>/<family>/<id>`. An ID that belongs to another family therefore cannot be redirected to this endpoint.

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

Resolves the URL of a sub-resource, such as a network's `settings`:

1. If you pass `parent` and it has a link named `link`, that published link is returned, with whatever version the API put on it.
2. Otherwise the URL is built from `id_or_url` and `template`, exactly as `resource_url` does.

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

The SDK's modules log through loggers named after the module: `eero.client` and `eero.api.<module>`. Most of them redact; `eero.client` and a few domain modules use plain standard-library loggers (listed in [Logging and redaction](/guides/logging-and-redaction/#what-gets-redacted)). You can use the same helpers in your own code. For configuration advice, see [Logging and redaction](/guides/logging-and-redaction/).

:::caution[Redaction is key-based]
Redaction looks at **mapping keys**: a dict passed as a log argument, a dict used as the message, and the `extra` dict. A plain string is never inspected. In `log.debug("token=%s", token)`, the bare string `token` is logged as-is, so pass a dict instead (`{"token": token}`). Keys match a pattern when they contain it as a substring, ignoring case. For example, `"mac"` also matches `machine_id`.
:::

The 26 default patterns (`eero.logging.DEFAULT_SENSITIVE_PATTERNS`) are: `token`, `password`, `passwd`, `secret`, `key`, `credential`, `session_id`, `session`, `cookie`, `auth`, `api_key`, `apikey`, `access_token`, `refresh_token`, `user_token`, `bearer`, `authorization`, `private`, `login`, `email`, `phone`, `sms`, `serial`, `mac`, `mac_address` and `ssid`.

Values are redacted as follows:

| Value | Redacted as |
|---|---|
| Under a **credential-shaped** key (token, password, passwd, secret, key, credential, session_id, session, cookie, auth, api_key, apikey, access_token, refresh_token, user_token, bearer, authorization, private) | `[REDACTED:<n>chars]`. Only the length is shown, whatever `visible_chars` is set to. |
| Under an **identifier-shaped** key (login, email, phone, sms, serial, mac, mac_address, ssid) | The first `visible_chars` characters, then `...[REDACTED:<n>chars]`. Only the length is shown when the value is no longer than `visible_chars`. |
| `None`, `bool`, a number, or an empty string under a sensitive key | `[NONE]`, `[REDACTED:bool]`, `[REDACTED:number]`, `[EMPTY]` |
| Nested mappings, lists and tuples | Walked recursively. A container more than 16 levels deep, or part of a reference cycle, becomes `[REDACTED:cyclic-or-too-deep]`. |

### get_secure_logger

```python
get_secure_logger(name: str, sensitive_patterns: Optional[FrozenSet[str]] = None, visible_chars: int = 4) -> SecureLoggerAdapter
```

Returns a `SecureLoggerAdapter` around `logging.getLogger(name)`, so you can use it in place of `logging.getLogger()`. When `sensitive_patterns` is `None` or empty, the default patterns are used. Results are cached: the same arguments return the same adapter instance.

```python
import logging
from eero import get_secure_logger

logging.basicConfig(level=logging.DEBUG)
log = get_secure_logger("myapp")

log.debug("login: %s", {"user_token": "YOUR-SESSION-TOKEN", "email": "you@example.com", "name": "Home"})
# login: {'user_token': '[REDACTED:18chars]', 'email': 'you@...[REDACTED:15chars]', 'name': 'Home'}
```

### SecureLoggerAdapter

```python
SecureLoggerAdapter(logger: logging.Logger, extra: Optional[Dict[str, Any]] = None, sensitive_patterns: FrozenSet[str] = DEFAULT_SENSITIVE_PATTERNS, visible_chars: int = 4) -> None
```

A `logging.LoggerAdapter` that redacts the message object, every positional argument, and the merged `extra` (the adapter's own `extra` plus the call's `extra`, where the call's keys win). All the level methods (`debug`, `info`, `warning`, `error`, `critical`, `exception`) go through `log()`:

```python
log(level: int, msg: Any, *args: Any, **kwargs: Any) -> None
process(msg: Any, kwargs: MutableMapping[str, Any]) -> Tuple[Any, MutableMapping[str, Any]]
```

When the level is disabled, `log()` returns before doing any redaction. A `stacklevel` keyword is honoured, so records are attributed to your code and not to the adapter.

### redact_sensitive

```python
redact_sensitive(value: Any, patterns: FrozenSet[str] = DEFAULT_SENSITIVE_PATTERNS, visible_chars: int = 4) -> Any
```

Returns a redacted copy of `value` and never modifies the argument. Mappings come back as plain `dict`s, and lists and tuples keep their type. Any other value, including a string, is returned unchanged.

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

Returns a **new** set: the default patterns plus `pattern`, lowercased. It does not change the global default, so pass the result to `get_secure_logger(..., sensitive_patterns=...)` or `redact_sensitive(..., patterns=...)`.

## eero.const

`eero.const` is importable but not in `eero.__all__`. These are the constants most callers need:

| Constant | Value | Use |
|---|---|---|
| `DEFAULT_USER_AGENT` | `'eero-ios/2026.8.1 (iPhone; iOS 18.5)'` | The `User-Agent` sent when `user_agent=None`. The cloud decides which capabilities to advertise from this string. |
| `LEGACY_USER_AGENT` | `'eero/3.0 (iPhone; iOS 17.0)'` | The previous default. Pass it as `user_agent=` to get the older, lower-capability behaviour. |
| `DEFAULT_ACCEPT_LANGUAGE` | `'en-US'` | Default `X-Accept-Language` value. |
| `MAX_RESPONSE_BYTES` | `10485760` (10 MiB) | Response bodies larger than this raise `EeroAPIException`. |
| `API_HOST` | `'https://api-user.e2ro.com'` | The API origin. Session credentials are sent only here. |
| `API_VERSION` / `API_VERSION_DEFAULT` | `'2.2'` | Default API version. `API_VERSION` is an alias kept for compatibility. |
| `API_ENDPOINT` | `'https://api-user.e2ro.com/2.2'` | Base URL that relative transport URLs resolve against. |
| `API_VERSION_DEVICE_WRITES` | `'2.3'` | Version used for device writes. |
| `API_VERSION_MULTISTATICIP`, `API_VERSION_SECONDARY_WAN` | `'2.3'` | Versions used by the multi-static-IP and secondary-WAN families. |
| `GET_RETRY_DELAY_SECONDS` | `0.5` | Fixed delay between GET retries. |
| `CACHE_TIMEOUT` | `60` | Defined, but **not used**. `EeroClient` takes its TTL only from its own `cache_timeout` argument (default `60`). |

`eero.const` also defines endpoint URLs (`LOGIN_ENDPOINT`, `LOGIN_VERIFY_ENDPOINT`, `LOGIN_RESEND_ENDPOINT`, `LOGIN_REFRESH_ENDPOINT`, `LOGOUT_ENDPOINT`, `ACCOUNT_ENDPOINT`, `DEVICE_UPDATE_ENDPOINT`), the helper `api_endpoint(version: str) -> str`, and a few internal values that the SDK uses itself.
