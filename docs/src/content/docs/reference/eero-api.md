---
title: EeroAPI
description: Reference for EeroAPI, the low-level async client with no cache and no preferred network, covering its constructor, context manager, own members, 38 domain attributes, and the transport methods that every domain object inherits.
---

`EeroAPI` is the low-level async client. It owns the authentication layer (`api.auth`) and exposes 38 domain objects as attributes, such as `api.networks`, `api.devices`, and `api.dns`. Use it when you want every call to reach the API and you pass `network_id` yourself. For most tasks, use [`EeroClient`](/reference/eero-client/) instead.

Compared with `EeroClient`, `EeroAPI` has:

- No cache.
- No preferred network. Every network-scoped domain method requires `network_id`.

Every domain method returns the API's raw JSON envelope as a `Dict[str, Any]`. See [Raw response format](/reference/raw-responses/). For guidance on when to choose `EeroAPI`, see [Low-level EeroAPI](/guides/low-level-api/).

```python
from eero import EeroAPI
```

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

The constructor takes the same options as the [`EeroClient` constructor](/reference/eero-client/#constructor), except `cache_timeout`.

| Name | Type | Default | Description |
|---|---|---|---|
| `session` | `Optional[aiohttp.ClientSession]` | `None` | The HTTP session to use. The SDK never closes a session that you pass in. When `None`, the SDK creates a session with a `DummyCookieJar` when you enter the context and closes it on exit. |
| `cookie_file` | `Optional[str]` | `None` | Path to a JSON credential file, written atomically with mode `0600`. With the keyring enabled, the file is the fallback store. Without the keyring, it's the only store. |
| `use_keyring` | `bool` | `True` | Whether to store the session token in the operating system keyring. With `use_keyring=False` and no `cookie_file`, the session token is held in memory only. |
| `send_legacy_cookie` | `bool` | `True` | Keyword-only. Whether to also send the session token as the legacy `s=` cookie on requests to the API host. This compatibility option is expected to be removed in a future major version. |
| `accept_language` | `str` | `'en-US'` | Keyword-only. Value of the `X-Accept-Language` header. |
| `user_agent` | `Optional[str]` | `None` | Keyword-only. Value of the `User-Agent` header. `None` means `eero.const.DEFAULT_USER_AGENT`. To get the older capability set, pass `eero.const.LEGACY_USER_AGENT`. |
| `get_retries` | `int` | `0` | Keyword-only. Number of extra attempts for a GET request that fails with a network error, a timeout, or a 5xx response. The delay between attempts is a fixed 0.5 seconds. The SDK never retries writes. |

**Raises**

- `EeroValidationException`: a header value isn't printable ASCII, or contains a carriage return (CR) or line feed (LF). In 8.5.3, a value with a single trailing newline passes this check.

:::caution[In 8.5.3, three options reach only `api.auth`]
The constructor passes `get_retries`, `accept_language`, and `send_legacy_cookie` only to `api.auth`. They apply to the authentication module's own requests (login, verification, resending the verification code, logout, and session refresh), not to domain calls. Only `user_agent` applies to every request.

For example, the domain object `EeroAPI(get_retries=3, accept_language="fr-FR", send_legacy_cookie=False).networks` still uses 0 retries, `en-US`, and the legacy cookie.
:::

## Context manager

```python
import asyncio

from eero import EeroAPI


async def main() -> None:
    async with EeroAPI() as api:
        response = await api.networks.get_network("YOUR-NETWORK-ID")
        print(response["meta"])


asyncio.run(main())
```

- **Entering** creates the HTTP session, unless you supplied one, and loads stored credentials.
- **Exiting** closes the session that the SDK created.
- **Re-entering**: you can enter the same instance again later. It gets a new HTTP session.
- **Calling before entering**: no credentials are loaded yet, so a domain call raises `EeroAuthenticationException("Not authenticated")`. A request that has a session token, for example after `api.auth.set_session_token()`, raises `RuntimeError` because the HTTP session doesn't exist yet.

## Own members

`EeroAPI` defines three authentication coroutines, `close()`, and two properties. The rest of the authentication API is on `api.auth`: `resend_verification_code`, `set_session_token`, `clear_session_token`, `clear_auth_data`, `refresh_session`, `get_auth_token`, and `ensure_authenticated`. See [`AuthAPI`](/reference/domains/auth/) and [Authentication](/configuration/authentication/).

### login

```python
async login(user_identifier: str) -> bool
```

Requests a verification code for an email address or phone number.

| Name | Type | Default | Description |
|---|---|---|---|
| `user_identifier` | `str` | Required | The account's email address or phone number, for example `"you@example.com"` or `"+15555550100"`. |

- **Returns** `True` when the API issued a pending session token, and `False` otherwise.
- **Raises** `EeroAuthenticationException` for every API error. A rate limit is the exception: it raises `EeroRateLimitException`.
- **Raises** `EeroNetworkException` or `EeroTimeoutException` for a network failure or a timeout.
- **Side effects**: the pending session token is never saved.

### verify

```python
async verify(verification_code: str) -> bool
```

Completes the login with the verification code.

| Name | Type | Default | Description |
|---|---|---|---|
| `verification_code` | `str` | Required | The verification code from the email or text message. |

- **Returns** `True` on success, and saves the session.
- **Raises** `EeroAuthenticationException` for a wrong verification code, or when no login is pending.

### logout

```python
async logout() -> bool
```

Ends the session on the server and deletes the local credentials.

- **Returns** `False` when the client isn't authenticated.
- **Returns** `True` after it deletes the local credentials. It deletes them even when the API call fails with a 401, another API error, a network error, or a timeout.
- **Raises** `EeroRateLimitException` or `EeroValidationException` when the API call fails that way. In this case, the local credentials are kept.

### close

```python
async close() -> None
```

Releases the HTTP session that the authentication layer created. Calling it more than once is safe. It never closes a session that you passed in.

### is_authenticated

<span class="api-tag api-tag--property" title="Property">property</span>

`bool`. `True` when a session token is present. The SDK doesn't track expiry.

### credentials_persisted

<span class="api-tag api-tag--property" title="Property">property</span>

`bool`. `False` only when the SDK read back the last saved session and no storage backend had kept it.

:::note
`EeroAPI` has no `set_preferred_network()` method and no `preferred_network_id` property. Both were removed in 5.0.0. Pass `network_id` explicitly, or use `EeroClient`.
:::

## Domain attributes

The constructor creates every domain attribute, so each one exists before you enter the context manager. Each class lives in `eero.api.<module>`, where the module name matches the attribute name.

| Attribute | Class | Methods | Purpose |
|---|---|---:|---|
| [`api.ac_compat`](/reference/domains/ac-compat/) | `ACCompatAPI` | 1 | AC compatibility |
| [`api.account`](/reference/domains/account/) | `AccountAPI` | 8 | The caller's account record and profile fields |
| [`api.auth`](/reference/domains/auth/) | `AuthAPI` | 12 | Login, verification, session token, and credential storage |
| [`api.backup`](/reference/domains/backup/) | `BackupAPI` | 4 | Backup internet |
| [`api.backup_access_points`](/reference/domains/backup-access-points/) | `BackupAccessPointsAPI` | 8 | Backup access points (backup Wi-Fi networks) |
| [`api.blacklist`](/reference/domains/blacklist/) | `BlacklistAPI` | 3 | Device block list |
| [`api.burst_reporters`](/reference/domains/burst-reporters/) | `BurstReportersAPI` | 1 | Burst reporters (live per-device usage) |
| [`api.data_usage`](/reference/domains/data-usage/) | `DataUsageAPI` | 12 | Data usage |
| [`api.ddns`](/reference/domains/ddns/) | `DdnsAPI` | 2 | Dynamic DNS (DDNS) |
| [`api.devices`](/reference/domains/devices/) | `DevicesAPI` | 10 | Devices |
| [`api.dhcp`](/reference/domains/dhcp/) | `DhcpAPI` | 4 | DHCP and WAN connection settings |
| [`api.diagnostics`](/reference/domains/diagnostics/) | `DiagnosticsAPI` | 2 | Diagnostics |
| [`api.dns`](/reference/domains/dns/) | `DnsAPI` | 7 | DNS settings |
| [`api.dns_policies`](/reference/domains/dns-policies/) | `DnsPoliciesAPI` | 13 | DNS policies |
| [`api.eeros`](/reference/domains/eeros/) | `EerosAPI` | 17 | eeros |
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
| [`api.sqm`](/reference/domains/sqm/) | `SqmAPI` | 2 | Smart Queue Management (SQM) |
| [`api.subnets`](/reference/domains/subnets/) | `SubnetsAPI` | 5 | Subnet configuration and per-subnet content filters |
| [`api.support`](/reference/domains/support/) | `SupportAPI` | 2 | Support |
| [`api.thread`](/reference/domains/thread/) | `ThreadAPI` | 4 | Thread |
| [`api.transfer`](/reference/domains/transfer/) | `TransferAPI` | 1 | Transfer statistics |
| [`api.updates`](/reference/domains/updates/) | `UpdatesAPI` | 3 | Updates |
| [`api.wan`](/reference/domains/wan/) | `WanAPI` | 4 | Multi-static IP and secondary WAN configuration |
| [`api.wpa3`](/reference/domains/wpa3/) | `Wpa3API` | 2 | Per-band WPA3 settings |

### `network_id` is required

On a domain object, every network-scoped method requires `network_id`. It's usually the first argument. Some methods also take an optional keyword-only `parent=` envelope. There's no default network.

```python
import asyncio

from eero import EeroAPI


async def main() -> None:
    async with EeroAPI() as api:
        eeros = await api.eeros.get_eeros("YOUR-NETWORK-ID")
        print(eeros["meta"])


asyncio.run(main())
```

When a method builds a URL from a bare ID, it first checks that the ID is a single path segment:

- The ID starts with a letter or digit.
- The ID contains only letters, digits, `.`, `_`, `:`, and `-`.
- The ID doesn't contain `..`.

An invalid ID raises `EeroValidationException` before the SDK sends any request.

Placeholders such as `YOUR-NETWORK-ID` on these pages stand for a real ID from a previous response. Each domain page lists the exact method signatures.

:::caution[Some domain writes restart every eero]
`DnsAPI` writes, `DhcpAPI.set_dhcp()`, and `SecurityAPI.set_mlo_mode()` restart every eero on the network. Several other `DhcpAPI`, `SecurityAPI`, and `WanAPI` setters may do the same. Some domain methods log one WARNING before the request because they restart every eero or because their side effects haven't been fully characterized. See the tags and warnings on each domain page.
:::

## Inherited transport methods

Every domain object, and `api.auth`, inherits these transport members. Use them only for an endpoint that the SDK doesn't wrap. When a domain method exists, use the domain method.

```python
async get(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async post(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async put(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async delete(url: str, auth_token: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]
async close() -> None
session      # property: aiohttp.ClientSession (raises RuntimeError before entering)
user_agent   # property: str, the User-Agent that this object sends
```

| Name | Type | Default | Description |
|---|---|---|---|
| `url` | `str` | Required | A relative path, which resolves against `https://api-user.e2ro.com/2.2`, or an absolute `http` or `https` URL, which the SDK uses as given. |
| `auth_token` | `Optional[str]` | `None` | The session token to attach. The SDK doesn't attach it automatically. Get it with `await api.auth.get_auth_token()`. |
| `**kwargs` | `Any` | none | Passed to `aiohttp`, for example `params=`, `json=`, `data=`, `headers=`, and `timeout=`. |

Behavior:

- **Credentials**: the SDK attaches `auth_token` only to requests on the API origin, as `X-User-Token` plus the legacy cookie when that's enabled. For any other origin, the SDK withholds the session token and logs a warning.
- **Request body**: you can supply at most one body: `json=`, `data=`, or an `encoding=` marker.
- **Rejected arguments**: these raise `EeroValidationException`:
  - `headers=` that sets `X-User-Token`, `Cookie`, or `Authorization`.
  - `allow_redirects=True`.
- **Timeout**: the default is `aiohttp.ClientTimeout(total=30, sock_read=10)`, unless you pass `timeout=`.
- **Responses and errors**: these work the same way as for domain methods. You get the raw envelope back, and error responses map to the [exception hierarchy](/reference/exceptions/). A redirect raises `EeroAPIException`. A body larger than `MAX_RESPONSE_BYTES` (10 MiB) raises `EeroAPIException`.
- **Retries**: `get()` follows the GET retry policy, and the SDK never retries the write methods. On domain objects in 8.5.3, `get_retries` is always `0`.
- **Session refresh**: on a domain object, a 401 that carries `error.session.refresh` triggers one session refresh and then one replay of the request. The transport of `api.auth` doesn't do this.
- **`close()` on a domain object** does nothing, because domain objects use the session that `api.auth` owns. Call `api.close()` instead.

```python
import asyncio

from eero import EeroAPI


async def main() -> None:
    async with EeroAPI() as api:
        token = await api.auth.get_auth_token()
        raw = await api.networks.get("networks/YOUR-NETWORK-ID", auth_token=token)
        print(raw["meta"])


asyncio.run(main())
```

## Related

- [EeroClient](/reference/eero-client/): the high-level client with a cache and a preferred network.
- [Low-level EeroAPI](/guides/low-level-api/): when to use `EeroAPI` and how to call an endpoint that the SDK doesn't wrap.
- [Exceptions](/reference/exceptions/): what domain and transport methods raise.
- [Utilities](/reference/utilities/): helpers that build API URLs from IDs and links.
