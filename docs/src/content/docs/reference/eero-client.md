---
title: EeroClient
description: Reference for EeroClient, the high-level async client that adds an in-memory read cache and a preferred network on top of EeroAPI, covering its constructor, lifecycle, properties, authentication, cache, network ID resolution, and method groups.
---

`EeroClient` is the high-level async client, and the one to use for most tasks. It wraps an [`EeroAPI`](/reference/eero-api/) and adds two features:

- An in-memory read cache with a time-to-live (TTL), which is how long an entry stays valid.
- A preferred network, so you can omit `network_id` from most calls.

Every API method returns the API's raw JSON envelope, `{"meta": {...}, "data": ...}`, as a `Dict[str, Any]`. See [Raw response format](/reference/raw-responses/).

`EeroClient` has 216 public members. Of these, 211 are coroutines, 3 are properties, and 2 are synchronous methods: `clear_cache()` and `set_preferred_network()`.

```python
from eero import EeroClient
```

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

| Name | Type | Default | Description |
|---|---|---|---|
| `session` | `Optional[aiohttp.ClientSession]` | `None` | The HTTP session to use. The SDK never closes a session that you pass in. When `None`, the client creates a session when you enter it and closes that session on exit. The created session uses a `DummyCookieJar`, so it never stores response cookies. |
| `cookie_file` | `Optional[str]` | `None` | Path to a JSON credential file. The SDK writes the file atomically with mode `0600` and refuses to write through a symbolic link. With `use_keyring=True`, the file is the fallback store. With `use_keyring=False`, it's the only store. |
| `use_keyring` | `bool` | `True` | Whether to store the session token in the operating system keyring. With `use_keyring=False` and no `cookie_file`, the session token is held in memory only and is lost when the process exits. |
| `cache_timeout` | `int` | `60` | Cache TTL, in seconds. This argument is the only source of the TTL. The SDK doesn't read `eero.const.CACHE_TIMEOUT`. |
| `send_legacy_cookie` | `bool` | `True` | Keyword-only. Whether to also send the session token as the legacy `s=` cookie on requests to the API host. This compatibility option is expected to be removed in a future major version. |
| `accept_language` | `str` | `'en-US'` | Keyword-only. Value of the `X-Accept-Language` header. |
| `user_agent` | `Optional[str]` | `None` | Keyword-only. Value of the `User-Agent` header. `None` means `eero.const.DEFAULT_USER_AGENT`. The cloud uses this string to decide which capabilities to advertise. To get the older, lower-capability behavior, pass `eero.const.LEGACY_USER_AGENT`. |
| `get_retries` | `int` | `0` | Keyword-only. Number of extra attempts for a GET request that fails with a network error, a timeout, or a 5xx response. The delay between attempts is a fixed 0.5 seconds. The SDK never retries writes, 4xx responses, or 429 responses. |

**Raises**

- [`EeroValidationException`](/reference/exceptions/#eerovalidationexception): `accept_language` or the resolved `user_agent` isn't printable ASCII, or contains a carriage return (CR) or line feed (LF). In 8.5.3, a value with a single trailing newline passes this check.

:::caution[In 8.5.3, three options reach only authentication requests]
`get_retries`, `accept_language`, and `send_legacy_cookie` apply only to the requests that the authentication module sends: login, verification, resending the verification code, logout, and session refresh. They don't apply to domain calls, which are all the data reads and writes. Only `user_agent` applies to every request.

As a result, every domain request in 8.5.3:

- Is never retried, whatever the value of `get_retries`.
- Sends `X-Accept-Language: en-US`.
- Sends the legacy `s=` cookie.

The source docstrings say these options apply "on every request". That overstates their effect in 8.5.3.
:::

**Example**

```python
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient(
        use_keyring=False,
        cookie_file="~/.config/eero/session.json",
        cache_timeout=30,
    ) as client:
        print(client.is_authenticated)


asyncio.run(main())
```

For guidance on choosing values, see [Client options](/configuration/client-options/) and [Session persistence](/configuration/session-persistence/).

## Lifecycle

Use the client as an async context manager:

```python
async with EeroClient() as client:
    ...
```

- **Entering** (`__aenter__`) creates the HTTP session, unless you passed one in, and loads stored credentials. This is the only point where the client loads credentials. Before you enter the client, `is_authenticated` is `False` even when a session token is stored.
- **Exiting** (`__aexit__`) closes the session that the client created. Exceptions raised inside the `async with` body propagate normally.
- **Re-entering**: you can use the same instance in another `async with` block later. It gets a new HTTP session.
- **Calling before entering**: no credentials are loaded yet, so an API method raises `EeroAuthenticationException("Not authenticated")`. A request that carries a session token, but runs before the HTTP session exists, raises `RuntimeError`.

If you don't use `async with`, call `__aenter__()` yourself and release the session with `close()`.

### close

```python
async close() -> None
```

Releases the HTTP session that the client created. Calling it more than once is safe. It does nothing in these cases:

- The client was never entered, or is already closed.
- You supplied the session yourself.

```python
import asyncio

from eero import EeroClient


async def main() -> None:
    client = EeroClient()
    await client.__aenter__()
    try:
        networks = await client.get_networks()
        print(networks["meta"])
    finally:
        await client.close()


asyncio.run(main())
```

## Properties

These properties are read-only and synchronous. Don't `await` them.

| Name | Type | Description |
|---|---|---|
| `is_authenticated` <span class="api-tag api-tag--property" title="Property">property</span> | `bool` | `True` when a session token is present. The SDK doesn't track expiry. Only the server decides whether a session is still valid, and it signals an invalid session with an HTTP 401. |
| `credentials_persisted` <span class="api-tag api-tag--property" title="Property">property</span> | `bool` | `False` only when the SDK read back the last saved session and no storage backend had kept it. For example, this happens with a keyring-only setup on a host whose keyring stores nothing. The return values of `login()` and `verify()` report the API outcome only, not whether the session was saved. |
| `preferred_network_id` <span class="api-tag api-tag--property" title="Property">property</span> | `Optional[str]` | The network that methods use when you omit `network_id`. It's always a `str`, even when the API returns the ID as an integer. |

## Authentication methods

This section covers `login()`, `verify()`, and `logout()`. The other authentication methods, `resend_verification_code()`, `set_session_token()`, `clear_session_token()`, and `clear_auth_data()`, are on the [Auth method group page](/reference/client/auth/). For the complete login flow, see [Authentication](/configuration/authentication/).

### login

```python
async login(user_identifier: str) -> bool
```

Requests a verification code for an email address or phone number.

| Name | Type | Default | Description |
|---|---|---|---|
| `user_identifier` | `str` | Required | The account's email address or phone number, for example `"you@example.com"` or `"+15555550100"`. |

- **Returns** `True` when the API issued a pending session token, and `False` otherwise.
- **Raises** `EeroAuthenticationException` for every API error, including a 400. The message starts with `Login failed: `. A rate limit is the exception: it raises `EeroRateLimitException`.
- **Raises** `EeroNetworkException` or `EeroTimeoutException` for a network failure or a timeout.
- **Side effects**: the pending session token is held in memory and never saved. If the login fails, the client restores the previous credentials. A successful call forgets a discovered preferred network.

### verify

```python
async verify(verification_code: str) -> bool
```

Completes the login with the verification code that the account received.

| Name | Type | Default | Description |
|---|---|---|---|
| `verification_code` | `str` | Required | The verification code from the email or text message. |

- **Returns** `True` on success.
- **Raises** `EeroAuthenticationException` for a wrong verification code, with `envelope` and `error_code` set.
- **Raises** `EeroAuthenticationException("No session token available. Login first.")` when no login is pending.
- **Side effects**: on success, the client saves the session, clears the cache, and forgets a discovered preferred network.

```python
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        if not client.is_authenticated:
            await client.login("you@example.com")
            await client.verify(input("Verification code: ").strip())
        print(client.credentials_persisted)


asyncio.run(main())
```

### logout

```python
async logout() -> bool
```

Ends the session on the server and deletes the local credentials.

- **Returns** `False`, and logs a warning, when the client isn't authenticated.
- **Returns** `True` after it deletes the local credentials from every backend. It deletes them even when the API call fails with a 401, another API error, a network error, or a timeout.
- **Raises** `EeroRateLimitException` or `EeroValidationException` when the API call fails that way. In this case, the local credentials are kept.
- **Side effects**: on success, the client clears the cache and forgets a discovered preferred network.

## Synchronous methods

### clear_cache

<span class="api-tag api-tag--sync" title="Synchronous: call without await">sync</span>

```python
clear_cache() -> None
```

Deletes every cached entry, whatever its age. A read that's already running when you call this method can't write its older result back into the cache.

### set_preferred_network

<span class="api-tag api-tag--sync" title="Synchronous: call without await">sync</span>

```python
set_preferred_network(network_id: Union[str, int]) -> None
```

Sets the network that methods use when you omit `network_id`.

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Union[str, int]` | Required | The network ID. The client stores it as a `str`. |

- The preference is held in memory only.
- A network that you set with this method is an explicit preferred network. It persists through `login()`, `verify()`, `logout()`, `set_session_token()`, and `clear_session_token()`.
- Only `clear_auth_data()` resets it.

```python
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        client.set_preferred_network("YOUR-NETWORK-ID")   # no await
        eeros = await client.get_eeros()                  # uses YOUR-NETWORK-ID
        print(eeros["meta"])


asyncio.run(main())
```

## Cache

The cache belongs to one `EeroClient` instance and lives in memory. Separate instances and processes don't share it.

- **TTL**: `cache_timeout` seconds (default `60`), measured with `time.monotonic()`. The client removes an expired entry the next time it looks the entry up.
- **Cached data**: `account`, `networks`, single `network` envelopes, `eeros`, `devices`, and `profiles`.
- **Bypass**: pass `refresh_cache=True`. Exactly nine methods take this argument: `get_account`, `get_networks`, `get_network`, `get_eeros`, `get_eero`, `get_devices`, `get_device`, `get_profiles`, and `get_profile`. These methods have the <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> tag.
- **Writes** invalidate the cache sections that they affect.
- **Session changes** clear the whole cache. These are `verify()`, `logout()`, `set_session_token()`, `clear_session_token()`, and `clear_auth_data()`.
- **Isolation**: the cache stores and returns deep copies, so changing a dictionary that you received can't change the cache.

For tuning advice, see [Network targeting and caching](/guides/targeting-and-caching/).

## Network ID resolution

A network-scoped `EeroClient` method chooses its network in this order:

1. The `network_id` that you pass.
2. `preferred_network_id`.
3. For the 24 auto-discovering methods only: the first network that `get_networks()` returns.

If none of these produces an ID, the method raises `EeroException("No network ID provided and no preferred network set")`.

These 24 methods auto-discover a network, and have the <span class="api-tag api-tag--auto-network" title="Falls back to the account's first network when no network is set">auto network</span> tag:

- `get_network`, `run_speed_test`, and `set_guest_network`.
- `get_eeros`, `get_eero`, and `reboot_eero`.
- `get_devices`, `get_device`, `get_device_labels`, `set_device_labels`, `pause_device`, `set_device_nickname`, `set_device_type`, `block_device`, `unblock_device`, and `update_device_via_link`.
- `get_profiles`, `get_profile`, `get_profile_devices`, `create_profile`, `delete_profile`, `pause_profile`, `rename_profile`, and `set_profile_devices`.

The other 162 network-scoped methods don't auto-discover. If you call one without `network_id` before a preferred network exists, it raises.

Two more rules apply:

- If no preferred network is set, `get_networks()` sets it to the first network it returns. This is a discovered preferred network, not an explicit one. `login()`, `verify()`, `logout()`, `set_session_token()`, and `clear_session_token()` forget a discovered preferred network. They keep a network that you set with `set_preferred_network()`.
- `clear_auth_data()` resets the preferred network, including an explicit one.

## Raw responses

Every API method returns the API's JSON envelope unchanged, except `get_networks()`, which can combine several responses:

- When `/networks` is empty, it builds its result from `/account`.
- The account record (`/account`) is the only place that lists networks that the account administers through Multi-Admin. When `/networks` isn't empty, `get_networks()` appends these networks after the owned networks, without duplicates. If the listing has a `count` field, the client recomputes `count`.

For details, see [`get_networks()`](/reference/client/networks/#get_networks).

## Method groups

The API methods are grouped by the [`EeroAPI` domain](/reference/eero-api/#domain-attributes) that each one wraps. Every group has its own page, and each method on that page is a heading whose anchor is the method name.

| Group | Methods | Wraps | Covers |
|---|---:|---|---|
| [`auth`](/reference/client/auth/) | 4 | `api.auth` | Resending the verification code, setting and clearing the session token, and deleting stored credentials. The page also lists `login`, `verify`, `logout`, and `close`. |
| [`ac-compat`](/reference/client/ac-compat/) | 1 | `api.ac_compat` | AC compatibility |
| [`account`](/reference/client/account/) | 8 | `api.account` | Account record, SMS countries, name, email, phone, and consents |
| [`backup`](/reference/client/backup/) | 4 | `api.backup` | Backup internet and cellular backup |
| [`backup-access-points`](/reference/client/backup-access-points/) | 8 | `api.backup_access_points` | Wi-Fi backup access points |
| [`blacklist`](/reference/client/blacklist/) | 3 | `api.blacklist` | The network's device block list |
| [`burst-reporters`](/reference/client/burst-reporters/) | 1 | `api.burst_reporters` | Live-usage bursts |
| [`data-usage`](/reference/client/data-usage/) | 12 | `api.data_usage` | Network, device, eero, and profile data usage |
| [`ddns`](/reference/client/ddns/) | 2 | `api.ddns` | Dynamic DNS |
| [`devices`](/reference/client/devices/) | 11 | `api.devices` | Connected devices: read, pause, block, rename, and labels |
| [`dhcp`](/reference/client/dhcp/) | 4 | `api.dhcp` | DHCP, WAN connection mode, NAT, and PPPoE |
| [`diagnostics`](/reference/client/diagnostics/) | 2 | `api.diagnostics` | Network diagnostics |
| [`dns`](/reference/client/dns/) | 7 | `api.dns` | DNS mode, custom servers, and caching |
| [`dns-policies`](/reference/client/dns-policies/) | 13 | `api.dns_policies` | Allow and block lists, ad and malware blocking, and content filters |
| [`eeros`](/reference/client/eeros/) | 15 | `api.eeros` | eeros: read, reboot, LEDs, nightlight, and ports |
| [`entitlements`](/reference/client/entitlements/) | 4 | `api.entitlements` | Entitled and upsell features, and model capabilities |
| [`events`](/reference/client/events/) | 3 | `api.events` | App events, channel utilization, and network scan |
| [`forwards`](/reference/client/forwards/) | 4 | `api.forwards` | Port forwards |
| [`insights`](/reference/client/insights/) | 6 | `api.insights` | Insights time series |
| [`members`](/reference/client/members/) | 10 | `api.members` | Members, admins, and invites |
| [`networks`](/reference/client/networks/) | 14 | `api.networks` | Networks, guest network, passwords, speed tests, and reboot |
| [`notifications`](/reference/client/notifications/) | 6 | `api.notifications` | Notification history and settings |
| [`ouicheck`](/reference/client/ouicheck/) | 1 | `api.ouicheck` | OUI check |
| [`permissions`](/reference/client/permissions/) | 1 | `api.permissions` | The caller's permissions on a network |
| [`power-saving`](/reference/client/power-saving/) | 5 | `api.power_saving` | Power saving and its schedules |
| [`profiles`](/reference/client/profiles/) | 8 | `api.profiles` | Profiles: create, rename, pause, and devices |
| [`reservations`](/reference/client/reservations/) | 4 | `api.reservations` | DHCP reservations |
| [`routing`](/reference/client/routing/) | 1 | `api.routing` | Routing table |
| [`schedule`](/reference/client/schedule/) | 8 | `api.schedule` | Scheduled pauses and bedtimes |
| [`security`](/reference/client/security/) | 12 | `api.security` | WPA3, band steering, UPnP, IPv6, MLO, and related settings |
| [`sqm`](/reference/client/sqm/) | 2 | `api.sqm` | Smart Queue Management (SQM) |
| [`subnets`](/reference/client/subnets/) | 5 | `api.subnets` | Subnet configuration and content filters |
| [`support`](/reference/client/support/) | 2 | `api.support` | Support information and requests |
| [`thread`](/reference/client/thread/) | 4 | `api.thread` | Thread |
| [`transfer`](/reference/client/transfer/) | 1 | `api.transfer` | Transfer statistics |
| [`updates`](/reference/client/updates/) | 3 | `api.updates` | Firmware updates |
| [`wan`](/reference/client/wan/) | 4 | `api.wan` | Multi-static IP and secondary WAN |
| [`wpa3`](/reference/client/wpa3/) | 2 | `api.wpa3` | Per-band WPA3 |

:::danger[Some writes restart every eero]
Every DNS write, [`set_dhcp()`](/reference/client/dhcp/#set_dhcp), and [`set_mlo_mode()`](/reference/client/security/#set_mlo_mode) restart every eero on the network, and all clients lose connectivity. These methods have the <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> tag. Other setters, including several security, DHCP, WAN, and subnet setters, have the <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> tag.

- Read the current value first, and write only when it differs from the value you want.
- Never retry these writes in a loop.
- Treat a 200 response as "accepted", not "applied". The restart follows the response: minutes later for DNS and DHCP writes, and within seconds for `set_mlo_mode()` in testing.
:::

### Convenience methods

`EeroClient` has two methods that don't wrap a domain method directly. Both call [`set_nightlight()`](/reference/client/eeros/#set_nightlight) with a single field. The Eeros page also lists them as [`set_nightlight_brightness`](/reference/client/eeros/#set_nightlight_brightness) and [`set_nightlight_schedule`](/reference/client/eeros/#set_nightlight_schedule).

```python
async set_nightlight_brightness(eero_id: str, brightness_percentage: int, network_id: Optional[str] = None) -> Dict[str, Any]
async set_nightlight_schedule(eero_id: str, schedule: Dict[str, Any], network_id: Optional[str] = None) -> Dict[str, Any]
```

- `set_nightlight_schedule()` passes `schedule` to the API unchanged.
- Both methods resolve `network_id` the same way as `set_nightlight()`: they use the preferred network and don't auto-discover one.

## Related

- [EeroAPI](/reference/eero-api/): the low-level client that `EeroClient` wraps.
- [Exceptions](/reference/exceptions/): what each method can raise.
- [Network targeting and caching](/guides/targeting-and-caching/): how to choose a network and tune the cache.
- [Authentication](/configuration/authentication/): the complete login flow.
