---
title: EeroAPI
description: Reference for EeroAPI, the low-level async aggregator. Covers the constructor, its own members, all 38 domain attributes, and the transport methods every domain object inherits.
---

```python
from eero import EeroAPI
```

`EeroAPI` is the low-level client. It owns the authentication layer (`api.auth`) and exposes 38 domain objects as attributes, for example `api.networks`, `api.devices` and `api.dns`.

Compared with [`EeroClient`](/reference/eero-client/), it has:

- **no cache**
- **no preferred network:** every network-scoped domain method takes `network_id` as a **required** argument.

Every domain method returns the API's raw JSON envelope as a `Dict[str, Any]`. For when to choose it over `EeroClient`, see [Low-level EeroAPI](/guides/low-level-api/).

## Constructor

```python
EeroAPI(
    session: Optional[aiohttp.ClientSession] = None,
    cookie_file: Optional[str] = None,
    use_keyring: bool = True,
    *,
    send_legacy_cookie: bool = True,
    accept_language: str = 'en-US',
    user_agent: Optional[str] = None,
    get_retries: int = 0,
) -> None
```

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `session` | `Optional[aiohttp.ClientSession]` | `None` | An HTTP session to use. The SDK never closes a session you pass in. When `None`, a session with a `DummyCookieJar` is created on entry and closed on exit. |
| `cookie_file` | `Optional[str]` | `None` | Path to a JSON credential file (written atomically, mode `0600`). Together with the keyring it is the fallback store; without the keyring it is the only store. |
| `use_keyring` | `bool` | `True` | Store the session token in the OS keyring. With `use_keyring=False` and no `cookie_file`, the token lives in memory only. |
| `send_legacy_cookie` | `bool` | `True` | Keyword-only. Also send the token as the legacy `s=` cookie on requests to the API host. This compatibility shim is expected to be removed in a future major version. |
| `accept_language` | `str` | `'en-US'` | Keyword-only. Value of the `X-Accept-Language` header. |
| `user_agent` | `Optional[str]` | `None` | Keyword-only. Value of the `User-Agent` header. `None` means `eero.const.DEFAULT_USER_AGENT`; pass `eero.const.LEGACY_USER_AGENT` to get the older capability set. |
| `get_retries` | `int` | `0` | Keyword-only. Number of extra attempts for a GET that fails with a network error, a timeout or a 5xx response, with a fixed 0.5 s delay between attempts. Writes are never retried. |

The constructor takes the same options as `EeroClient`, except `cache_timeout`. Header values must be printable ASCII with no CR or LF, otherwise the constructor raises `EeroValidationException` (in 8.5.3 a single trailing newline is not caught).

:::caution[Which options reach which requests in 8.5.3]
`get_retries`, `accept_language` and `send_legacy_cookie` are passed only to `api.auth`. They apply to the authentication module's own requests (login, verification, resending the code, logout and session refresh), not to domain calls. Only `user_agent` propagates to every request.

You can see this on any domain object. For example, `EeroAPI(get_retries=3, accept_language="fr-FR", send_legacy_cookie=False).networks` still uses 0 retries, `en-US` and the legacy cookie.
:::

## Context manager

```python
async with EeroAPI() as api:
    response = await api.networks.get_network("YOUR-NETWORK-ID")
```

Entering creates the HTTP session (unless you supplied one) and loads stored credentials. Exiting closes the session the SDK created. You can enter the same instance again later, and it gets a new session. Before entering, no credentials are loaded, so a domain call raises `EeroAuthenticationException("Not authenticated")`; a request that does have a token (for example after `api.auth.set_session_token()`) raises `RuntimeError` because there is no HTTP session yet.

## Own members

### login

```python
async login(user_identifier: str) -> bool
```

Requests a verification code for an email address or phone number. It returns `True` when a pending token was issued, and `False` otherwise. Every API error is raised as `EeroAuthenticationException`, except a rate limit (`EeroRateLimitException`); network failures and timeouts raise `EeroNetworkException` or `EeroTimeoutException`. The pending token is never saved.

### verify

```python
async verify(verification_code: str) -> bool
```

Completes the login. On success it returns `True` and saves the session. A wrong code, or calling it with no login pending, raises `EeroAuthenticationException`.

### logout

```python
async logout() -> bool
```

Returns `False` when the client is not authenticated. Otherwise it calls the API and then destroys the local credentials, even if the call failed with a 401, another API error, a network error or a timeout, and returns `True`. A rate limit or a validation error from the call propagates, and the local credentials are kept.

### close

```python
async close() -> None
```

Releases the HTTP session the authentication layer created. Calling it again is harmless, and it never closes a session you passed in.

### is_authenticated

`bool` property. `True` when a session token is present. The SDK does not track expiry.

### credentials_persisted

`bool` property. `False` only when the last session save was read back and no storage backend had kept it.

The rest of the authentication API is on `api.auth`: `resend_verification_code`, `set_session_token`, `clear_session_token`, `clear_auth_data`, `refresh_session`, `get_auth_token` and `ensure_authenticated`. See [`AuthAPI`](/reference/domains/auth/) and [Authentication](/configuration/authentication/).

:::note
`EeroAPI` has no `set_preferred_network()` or `preferred_network_id`. Both were removed in 5.0.0. Pass `network_id` explicitly, or use `EeroClient`.
:::

## Domain attributes

Every attribute is created in the constructor, so it exists before you enter the context manager. All the classes live in `eero.api.<module>`, where the module name matches the attribute name.

| Attribute | Class | Methods | Purpose |
|---|---|---:|---|
| [`api.ac_compat`](/reference/domains/ac-compat/) | `ACCompatAPI` | 1 | AC compatibility |
| [`api.account`](/reference/domains/account/) | `AccountAPI` | 8 | The caller's account record and profile fields |
| [`api.auth`](/reference/domains/auth/) | `AuthAPI` | 12 | Authentication: login, verification, session token, credential storage |
| [`api.backup`](/reference/domains/backup/) | `BackupAPI` | 4 | Backup internet |
| [`api.backup_access_points`](/reference/domains/backup-access-points/) | `BackupAccessPointsAPI` | 8 | Backup access points (backup Wi-Fi networks) |
| [`api.blacklist`](/reference/domains/blacklist/) | `BlacklistAPI` | 3 | Device block list |
| [`api.burst_reporters`](/reference/domains/burst-reporters/) | `BurstReportersAPI` | 1 | Burst reporters (live per-device usage) |
| [`api.data_usage`](/reference/domains/data-usage/) | `DataUsageAPI` | 12 | Data usage |
| [`api.ddns`](/reference/domains/ddns/) | `DdnsAPI` | 2 | Dynamic DNS (DDNS) enable/disable |
| [`api.devices`](/reference/domains/devices/) | `DevicesAPI` | 10 | Devices |
| [`api.dhcp`](/reference/domains/dhcp/) | `DhcpAPI` | 4 | DHCP and WAN connection settings |
| [`api.diagnostics`](/reference/domains/diagnostics/) | `DiagnosticsAPI` | 2 | Diagnostics |
| [`api.dns`](/reference/domains/dns/) | `DnsAPI` | 7 | DNS settings |
| [`api.dns_policies`](/reference/domains/dns-policies/) | `DnsPoliciesAPI` | 13 | DNS policies |
| [`api.eeros`](/reference/domains/eeros/) | `EerosAPI` | 17 | Eero devices (nodes) |
| [`api.entitlements`](/reference/domains/entitlements/) | `EntitlementsAPI` | 4 | Entitlements |
| [`api.events`](/reference/domains/events/) | `EventsAPI` | 3 | Events |
| [`api.forwards`](/reference/domains/forwards/) | `ForwardsAPI` | 4 | Port forwards |
| [`api.insights`](/reference/domains/insights/) | `InsightsAPI` | 6 | Insights |
| [`api.members`](/reference/domains/members/) | `MembersAPI` | 10 | Members |
| [`api.networks`](/reference/domains/networks/) | `NetworksAPI` | 14 | Networks |
| [`api.notifications`](/reference/domains/notifications/) | `NotificationsAPI` | 6 | Notifications |
| [`api.ouicheck`](/reference/domains/ouicheck/) | `OUICheckAPI` | 1 | OUI check |
| [`api.permissions`](/reference/domains/permissions/) | `PermissionsAPI` | 1 | Permissions |
| [`api.power_saving`](/reference/domains/power-saving/) | `PowerSavingAPI` | 5 | Power-saving settings and schedules |
| [`api.profiles`](/reference/domains/profiles/) | `ProfilesAPI` | 8 | Profiles |
| [`api.reservations`](/reference/domains/reservations/) | `ReservationsAPI` | 4 | DHCP reservations |
| [`api.routing`](/reference/domains/routing/) | `RoutingAPI` | 1 | Routing |
| [`api.schedule`](/reference/domains/schedule/) | `ScheduleAPI` | 8 | Schedules |
| [`api.security`](/reference/domains/security/) | `SecurityAPI` | 12 | Security settings |
| [`api.sqm`](/reference/domains/sqm/) | `SqmAPI` | 2 | SQM/QoS |
| [`api.subnets`](/reference/domains/subnets/) | `SubnetsAPI` | 5 | Subnet configuration and per-subnet content filters |
| [`api.support`](/reference/domains/support/) | `SupportAPI` | 2 | Support |
| [`api.thread`](/reference/domains/thread/) | `ThreadAPI` | 4 | Thread |
| [`api.transfer`](/reference/domains/transfer/) | `TransferAPI` | 1 | Transfer statistics |
| [`api.updates`](/reference/domains/updates/) | `UpdatesAPI` | 3 | Updates |
| [`api.wan`](/reference/domains/wan/) | `WanAPI` | 4 | Multi-static IP and secondary WAN configuration |
| [`api.wpa3`](/reference/domains/wpa3/) | `Wpa3API` | 2 | Per-band WPA3 settings |

### `network_id` is required

On a domain object, `network_id` is a required argument of every network-scoped method. It usually comes first, and some methods also take an optional keyword-only `parent=` envelope. There is no default network.

```python
async with EeroAPI() as api:
    eeros = await api.eeros.get_eeros("YOUR-NETWORK-ID")
```

When a method builds a URL from a bare ID, it first checks that the ID is a single path segment. The ID must start with a letter or digit, and may contain only letters, digits, `.`, `_`, `:` and `-`, with no `..`. An invalid ID raises `EeroValidationException` before any request is sent.

Placeholders such as `YOUR-NETWORK-ID` on these pages stand for a real ID taken from a previous response.

The method pages list the exact signatures.

:::caution
`DnsAPI` writes, `DhcpAPI` writes and several `SecurityAPI` and `WanAPI` setters can reboot every eero on the network. Some domain methods log a single WARNING before the request because their side effects have not been fully characterised. See the warnings on each domain page.
:::

## Inherited transport methods

Every domain object, and `api.auth`, inherits these transport members. They are **low-level escape hatches** for an endpoint the SDK does not wrap. Prefer a domain method whenever one exists.

```python
async get(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async post(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async put(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async delete(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async close() -> None
session      # property: aiohttp.ClientSession (raises RuntimeError before entering)
user_agent   # property: str, the User-Agent this object sends
```

How these behave:

- **URLs.** A relative `url` resolves against `https://api-user.e2ro.com/2.2`. An absolute `http(s)` URL is used as given.
- **Authentication.** The token is **not** attached automatically. Pass `auth_token=`, for example the value of `await api.auth.get_auth_token()`. Even then, the SDK attaches it only to requests on the API origin (`X-User-Token`, plus the legacy cookie when enabled). For any other origin it withholds the token and logs a warning.
- **Keyword arguments** go to `aiohttp`. Examples are `params=`, `json=`, `data=`, `headers=` and `timeout=`. You may supply at most one body (`json=`, `data=` or an `encoding=` marker).
  - `headers=` may not set `X-User-Token`, `Cookie` or `Authorization`.
  - `allow_redirects=True` is rejected.
  - Both of these raise `EeroValidationException`.
- **Timeouts.** The default is `aiohttp.ClientTimeout(total=30, sock_read=10)`, unless you pass `timeout=`.
- **Responses and errors** work exactly as for domain methods. You get the raw envelope back, a redirect raises `EeroAPIException`, and error responses map to the [exception hierarchy](/reference/exceptions/). Bodies larger than `MAX_RESPONSE_BYTES` (10 MiB) raise `EeroAPIException`.
- **Retries.** `get()` follows the GET retry policy and the write methods are never retried. On domain objects in 8.5.3, `get_retries` is always `0` (see the caution above).
- **Session refresh.** On a domain object, a 401 carrying `error.session.refresh` triggers one transparent session refresh and then a single replay of the request. The transport of `api.auth` does not do this.
- **`close()` on a domain object** does nothing, because domain objects borrow the session from `api.auth`. Call `api.close()` instead.

```python
async with EeroAPI() as api:
    token = await api.auth.get_auth_token()
    raw = await api.networks.get("networks/YOUR-NETWORK-ID", auth_token=token)
```

For more on the escape hatch, see [Low-level EeroAPI](/guides/low-level-api/).
