---
title: EeroClient
description: Reference for EeroClient, the high-level async client. Covers the constructor and its options, session lifecycle, properties, cache semantics, network-id resolution and the index of method groups.
---

```python
from eero import EeroClient
```

`EeroClient` is the high-level async client. It wraps an [`EeroAPI`](/reference/eero-api/) and adds two things:

- an in-memory cache with a time-to-live (TTL)
- a preferred network, so you can leave `network_id` out of most calls.

Every API method returns the API's raw JSON envelope, `{"meta": {...}, "data": ...}`, as a `Dict[str, Any]`.

Of the 216 public members, 211 are coroutines. The rest are 3 properties and 2 plain methods, `clear_cache()` and `set_preferred_network()`.

## Constructor

```python
EeroClient(
    session: Optional[aiohttp.ClientSession] = None,
    cookie_file: Optional[str] = None,
    use_keyring: bool = True,
    cache_timeout: int = 60,
    *,
    send_legacy_cookie: bool = True,
    accept_language: str = 'en-US',
    user_agent: Optional[str] = None,
    get_retries: int = 0,
) -> None
```

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `session` | `Optional[aiohttp.ClientSession]` | `None` | An HTTP session to use. The SDK never closes a session you pass in. When `None`, the client creates a session with a `DummyCookieJar` (response cookies are never stored) when you enter it, and closes that session on exit. |
| `cookie_file` | `Optional[str]` | `None` | Path to a JSON credential file. The SDK writes it atomically with mode `0600` and refuses to write through a symlink. Together with `use_keyring=True` it is the fallback store; without the keyring it is the only store. |
| `use_keyring` | `bool` | `True` | Store the session token in the OS keyring. With `use_keyring=False` and no `cookie_file`, the token is held in memory only and is lost when the process exits. |
| `cache_timeout` | `int` | `60` | Cache TTL, in seconds. This argument is the only source of the TTL: `eero.const.CACHE_TIMEOUT` is not read. |
| `send_legacy_cookie` | `bool` | `True` | Keyword-only. Also send the session token as the legacy `s=` cookie on requests to the API host. This is a compatibility shim and is expected to be removed in a future major version. |
| `accept_language` | `str` | `'en-US'` | Keyword-only. Value of the `X-Accept-Language` header. |
| `user_agent` | `Optional[str]` | `None` | Keyword-only. Value of the `User-Agent` header. `None` means `eero.const.DEFAULT_USER_AGENT`. The cloud uses this string to decide which capabilities to advertise; pass `eero.const.LEGACY_USER_AGENT` to get the older, lower-capability behaviour. |
| `get_retries` | `int` | `0` | Keyword-only. Number of extra attempts for a GET that fails with a network error, a timeout or a 5xx response, with a fixed 0.5 s delay between attempts. Writes are never retried, and neither are 4xx or 429 responses. |

`accept_language` and the resolved `user_agent` must be printable ASCII with no CR or LF. Otherwise the constructor raises [`EeroValidationException`](/reference/exceptions/#eerovalidationexception) (in 8.5.3 a single trailing newline is not caught).

:::caution[Which options reach which requests in 8.5.3]
`get_retries`, `accept_language` and `send_legacy_cookie` apply only to the authentication module's own requests: login, verification, resending the code, logout and session refresh. They are not applied to domain calls, which are all the data reads and writes. Only `user_agent` propagates to every request.

In practice, a domain request:

- is never retried, whatever `get_retries` is set to
- always sends `X-Accept-Language: en-US`
- always sends the legacy `s=` cookie.

The parameter descriptions in the source docstrings ("on every request") overstate this.
:::

For guidance on choosing values, see [Client options](/configuration/client-options/) and [Session persistence](/configuration/session-persistence/).

## Lifecycle

```python
async with EeroClient() as client:
    ...
```

- **Entering** (`__aenter__`) creates the HTTP session, unless you passed one in, and **loads stored credentials**. Credentials are loaded only at this point. Before you enter the client, `is_authenticated` is `False` even when a token is stored.
- **Exiting** (`__aexit__`) closes the session the client created. Exceptions raised inside the `async with` body propagate normally.
- You can use the same instance in `async with` again later. It gets a new session.
- Before entering, no credentials are loaded, so an API method raises `EeroAuthenticationException("Not authenticated")`. A request that does carry a token but runs before the session exists raises `RuntimeError`.

If you don't use `async with`, call `__aenter__()` yourself and release the session with `close()`:

### close

```python
async close() -> None
```

Releases the HTTP session the client created. Calling it again is harmless: it does nothing when no session was created (the client was never entered, or is already closed) and when you supplied the session yourself.

## Properties

These are read-only properties. Do not `await` them.

| Property | Type | Meaning |
|---|---|---|
| `is_authenticated` | `bool` | `True` when a session token is present. The SDK does not track expiry; only the server decides whether a session is still valid, by answering with a 401. |
| `credentials_persisted` | `bool` | `False` only when the last session save was read back and no storage backend had kept it. This happens, for example, with a keyring-only setup on a host whose keyring does nothing. `login()` and `verify()` report the API outcome only, not persistence. |
| `preferred_network_id` | `Optional[str]` | The network that methods use when you omit `network_id`. It is always a `str`, even when the API returns the ID as an integer. |

## Authentication methods

The core three are summarised here; their full entries are on the [`auth` page](/reference/client/auth/#login). The other authentication methods (`resend_verification_code`, `set_session_token`, `clear_session_token`, `clear_auth_data`) are in the [`auth` method group](/reference/client/auth/). For the full flow, see [Authentication](/configuration/authentication/).

### login

```python
async login(user_identifier: str) -> bool
```

Requests a one-time verification code for an email address or phone number, for example `"you@example.com"` or `"+15555550100"`.

- Returns `True` when the API issued a pending token, and `False` otherwise.
- Every API error, including a 400, is raised as `EeroAuthenticationException`, except a rate limit (`EeroRateLimitException`). Network failures and timeouts raise `EeroNetworkException` or `EeroTimeoutException`.
- The pending token is held in memory and never saved. If the login fails, the previous credentials are restored.
- A successful call forgets an auto-discovered preferred network.

### verify

```python
async verify(verification_code: str) -> bool
```

Completes the login with the code the user received.

- On success it returns `True`, saves the session, clears the cache and forgets an auto-discovered preferred network.
- A wrong code raises `EeroAuthenticationException`, with `envelope` and `error_code` set.
- Calling it with no login pending raises `EeroAuthenticationException("No session token available. Login first.")`.

### logout

```python
async logout() -> bool
```

Ends the session on the server.

- Returns `False`, and logs a warning, if the client is not authenticated.
- Otherwise it destroys the local credentials in every backend, even if the API call fails with a 401, another API error, a network error or a timeout, and returns `True`. A rate limit or validation error from the call propagates, and the local credentials are kept.
- On success it clears the cache and forgets an auto-discovered preferred network.

## Synchronous methods

### clear_cache

```python
clear_cache() -> None
```

Drops every cached entry, whatever its age. A read that is already running when you call this cannot write its older result back into the cache.

### set_preferred_network

```python
set_preferred_network(network_id: Union[str, int]) -> None
```

Sets the network to use when a call leaves out `network_id`. The value is stored as a `str`.

- The preference is held in memory only.
- A network you set explicitly survives `login`, `verify`, `logout`, `set_session_token` and `clear_session_token`.
- Only `clear_auth_data()` resets it.

## Cache semantics

The cache belongs to a single `EeroClient` instance and lives in memory. Separate instances and processes don't share it.

- **TTL:** `cache_timeout` seconds (default `60`), measured with `time.monotonic()`. An expired entry is removed when it is next looked up.
- **What is cached:** `account`, `networks`, single `network` envelopes, `eeros`, `devices` and `profiles`.
- **Bypassing the cache:** pass `refresh_cache=True`. Exactly nine methods take this argument: `get_account`, `get_networks`, `get_network`, `get_eeros`, `get_eero`, `get_devices`, `get_device`, `get_profiles` and `get_profile`.
- **Writes** invalidate the cache sections they affect.
- **Session changes** clear the whole cache. These are `verify()`, `logout()`, `set_session_token()`, `clear_session_token()` and `clear_auth_data()`.
- **Isolation:** the cache stores and serves deep copies, so changing a dict you got back can never corrupt the cache.

For tuning advice, see [Network targeting and caching](/guides/targeting-and-caching/).

## Network-id resolution

A network-scoped `EeroClient` method chooses its network in this order:

1. the `network_id` you pass
2. `preferred_network_id`
3. **only for the 24 auto-discovering methods listed below:** the first network returned by `get_networks()`.

If none of these produces an ID, the method raises `EeroException("No network ID provided and no preferred network set")`.

These 24 methods auto-discover:

- `get_network`, `run_speed_test`, `set_guest_network`
- `get_eeros`, `get_eero`, `reboot_eero`
- `get_devices`, `get_device`, `get_device_labels`, `set_device_labels`, `pause_device`, `set_device_nickname`, `set_device_type`, `block_device`, `unblock_device`, `update_device_via_link`
- `get_profiles`, `get_profile`, `get_profile_devices`, `create_profile`, `delete_profile`, `pause_profile`, `rename_profile`, `set_profile_devices`

The other 160 network-scoped methods do **not** auto-discover. Called without `network_id` before a preferred network exists, they raise.

Two more rules apply:

- If no preferred network is set yet, `get_networks()` sets it to the first network it returns. A network chosen this way is "discovered", not "explicit": `login`, `verify`, `logout`, `set_session_token` and `clear_session_token` forget it. A network set with `set_preferred_network()` is kept.
- `clear_auth_data()` resets the preferred network, including one you set explicitly.

## Raw responses

Every API method returns the API's JSON envelope unchanged. The one exception is `get_networks()`, which may combine several responses:

- When `/networks` is empty, it builds its result from `/account`.
- Networks the account administers through Multi-Admin are listed only on `/account`. When `/networks` is not empty, these are appended after the owned networks, without duplicates. If the listing has a `count` field, `count` is recomputed.

See [get_networks](/reference/client/networks/#get_networks) for the details.

## Method groups

The API methods are grouped by the [`EeroAPI` domain](/reference/eero-api/#domain-attributes) each one delegates to. Every group has its own page, and each method on it is a heading whose anchor is the method name.

| Group | Methods | Wraps | Covers |
|---|---:|---|---|
| [`auth`](/reference/client/auth/) | 4 | `api.auth` | Resending the code, seeding and clearing the session token, wiping stored credentials. The page also covers the client's own `login`, `verify`, `logout` and `close` |
| [`ac-compat`](/reference/client/ac-compat/) | 1 | `api.ac_compat` | AC compatibility |
| [`account`](/reference/client/account/) | 8 | `api.account` | Account record, SMS countries, name, email, phone and consents |
| [`backup`](/reference/client/backup/) | 4 | `api.backup` | Backup internet and cellular backup |
| [`backup-access-points`](/reference/client/backup-access-points/) | 8 | `api.backup_access_points` | Wi-Fi backup access points |
| [`blacklist`](/reference/client/blacklist/) | 3 | `api.blacklist` | The network's device block list |
| [`burst-reporters`](/reference/client/burst-reporters/) | 1 | `api.burst_reporters` | Live-usage bursts |
| [`data-usage`](/reference/client/data-usage/) | 12 | `api.data_usage` | Network, device, eero and profile data usage |
| [`ddns`](/reference/client/ddns/) | 2 | `api.ddns` | Dynamic DNS |
| [`devices`](/reference/client/devices/) | 11 | `api.devices` | Connected devices: read, pause, block, rename, labels |
| [`dhcp`](/reference/client/dhcp/) | 4 | `api.dhcp` | DHCP, WAN connection mode, NAT, PPPoE |
| [`diagnostics`](/reference/client/diagnostics/) | 2 | `api.diagnostics` | Network diagnostics |
| [`dns`](/reference/client/dns/) | 7 | `api.dns` | DNS mode, custom servers, caching |
| [`dns-policies`](/reference/client/dns-policies/) | 13 | `api.dns_policies` | Allow and block lists, ad and malware blocking, content filters |
| [`eeros`](/reference/client/eeros/) | 15 | `api.eeros` | Eero nodes: read, reboot, LEDs, nightlight, ports |
| [`entitlements`](/reference/client/entitlements/) | 4 | `api.entitlements` | Entitled and upsell features, model capabilities |
| [`events`](/reference/client/events/) | 3 | `api.events` | App events, channel utilisation, network scan |
| [`forwards`](/reference/client/forwards/) | 4 | `api.forwards` | Port forwards |
| [`insights`](/reference/client/insights/) | 6 | `api.insights` | Insights time series |
| [`members`](/reference/client/members/) | 10 | `api.members` | Members, admins and invites |
| [`networks`](/reference/client/networks/) | 14 | `api.networks` | Networks, guest network, passwords, speed tests, reboot |
| [`notifications`](/reference/client/notifications/) | 6 | `api.notifications` | Notification history and settings |
| [`ouicheck`](/reference/client/ouicheck/) | 1 | `api.ouicheck` | OUI check |
| [`permissions`](/reference/client/permissions/) | 1 | `api.permissions` | The caller's permissions on a network |
| [`power-saving`](/reference/client/power-saving/) | 5 | `api.power_saving` | Power saving and its schedules |
| [`profiles`](/reference/client/profiles/) | 8 | `api.profiles` | Profiles: create, rename, pause, devices |
| [`reservations`](/reference/client/reservations/) | 4 | `api.reservations` | DHCP reservations |
| [`routing`](/reference/client/routing/) | 1 | `api.routing` | Routing table |
| [`schedule`](/reference/client/schedule/) | 8 | `api.schedule` | Scheduled pauses and bedtimes |
| [`security`](/reference/client/security/) | 12 | `api.security` | WPA3, band steering, UPnP, IPv6, MLO and related settings |
| [`sqm`](/reference/client/sqm/) | 2 | `api.sqm` | Smart Queue Management |
| [`subnets`](/reference/client/subnets/) | 5 | `api.subnets` | Subnet configuration and content filters |
| [`support`](/reference/client/support/) | 2 | `api.support` | Support information and requests |
| [`thread`](/reference/client/thread/) | 4 | `api.thread` | Thread |
| [`transfer`](/reference/client/transfer/) | 1 | `api.transfer` | Transfer statistics |
| [`updates`](/reference/client/updates/) | 3 | `api.updates` | Firmware updates |
| [`wan`](/reference/client/wan/) | 4 | `api.wan` | Multi-static IP and secondary WAN |
| [`wpa3`](/reference/client/wpa3/) | 2 | `api.wpa3` | Per-band WPA3 |

:::danger[Some writes restart the whole mesh]
A DNS write reboots every eero on the network, and all clients lose connectivity. DHCP writes do the same. Several security and WAN setters are marked "may reboot the mesh".

- Read the current value first, and write only when it differs from what you want.
- Never retry these writes in a loop.
- Treat a 200 as "accepted", not "applied": the reboot follows minutes later.

The method pages flag each affected method.
:::

### Convenience methods outside the groups

`EeroClient` has two methods that do not wrap a domain method directly. Both call [`set_nightlight`](/reference/client/eeros/#set_nightlight) with a single field. They are also listed on the `eeros` page as [`set_nightlight_brightness`](/reference/client/eeros/#set_nightlight_brightness) and [`set_nightlight_schedule`](/reference/client/eeros/#set_nightlight_schedule).

```python
async set_nightlight_brightness(eero_id: str, brightness_percentage: int, network_id: Optional[str] = None) -> Dict[str, Any]
async set_nightlight_schedule(eero_id: str, schedule: Dict[str, Any], network_id: Optional[str] = None) -> Dict[str, Any]
```

`schedule` is passed to the API unchanged. Both methods resolve `network_id` the same way as `set_nightlight`: they use the preferred network and do not auto-discover one.
