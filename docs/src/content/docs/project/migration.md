---
title: Migration guide
description: Upgrade code that uses eero-api across major versions, from 1.x to 8.5.3, newest first, with the breaking change in each release and before-and-after code.
---

Upgrade your code from an older eero-api release to 8.5.3. The sections run newest first; start at the section for the version you use now and work up.

Each section lists what broke, shows the old and new code, and ends with a checklist of what to search for in your code. For every change, including fixes and features, see the [changelog](https://github.com/fulviofreitas/eero-api/blob/master/CHANGELOG.md). For symbols that are deprecated now, see [Deprecations and removals](/project/deprecations/).

The snippets on this page run inside `async with EeroClient() as client:` in an `async def` function, unless they show their own setup.

## Upgrade safely

1. Pin an exact version, such as `eero-api==8.5.3`, or a narrow range. The SDK tracks an undocumented API, and breaking changes ship as new major versions.
2. Read the changelog for every major version between your current version and the target. Don't skip versions when you judge the impact.
3. Search your code for the patterns in the checklist of each section you cross.
4. Run your test suite against the new version before you deploy it. For scheduled jobs that write settings, run them once by hand first.

These searches find the most common breakage:

- `eero.models`, or attribute access on a result, such as `result.name`: results are dictionaries since 2.0.0.
- `*Error` exception names, such as `EeroAuthenticationError`: the SDK has only ever used `*Exception` names. A name that ends in `Error` is a bug in your code, not a rename.
- `network_id` passed positionally in the wrong place. It's the first positional argument on `EeroAPI` domain methods and an optional trailing argument on `EeroClient` methods.
- DNS writes: `set_custom_dns(`, `set_dns_mode(`, `clear_custom_dns(`, and `set_dns_caching(`. They were no-ops before 7.0.0 and restart the mesh now.
- Any method in the [removal history](/project/deprecations/#removal-history).

## Changes within 8.x

Minor and patch releases in 8.x don't remove anything, but some change behavior that your code might depend on.

| Release | Change | What to do |
|---|---|---|
| 8.5.3 | Power-saving writes accept full English day names in any case and send them capitalized, such as `"Monday"`. | Pass full day names. An abbreviation such as `"mon"` raises `EeroValidationException`. |
| 8.5.2 | The read cache removes expired and cleared entries instead of keeping placeholders. | Nothing. |
| 8.5.1 | `get_networks()` and automatic network discovery handle the count container `{"count": N, "data": [...]}`. | Remove any workaround, such as calling `set_preferred_network()` before `get_networks()`. |
| 8.5.0 | New: [`set_profile_content_filters()`](/reference/client/dns-policies/#set_profile_content_filters), and the content-category flags in [`get_profile_dns_policies()`](/reference/client/dns-policies/#get_profile_dns_policies). | Read the flags, write only the ones that differ, and read back. The write needs Eero Plus and isn't verified. |
| 8.4.4 | Scheduled pauses: `get_schedules()` reads the profile's `schedule` list, day names are sent capitalized, and `update_schedule()` merges your changes over the current values. | Stop working around the old behavior. `create_schedule()` and `update_schedule()` return the profile envelope, not the schedule. |
| 8.4.3 | `set_sqm()` sends the flat JSON body `{"sqm": bool}`, which applies. Before 8.4.3 the write returned 200 without changing anything. | Review code that calls `set_sqm()`; it now takes effect. |
| 8.4.2 | `EeroClient.get_networks()` includes networks that the account administers through an invitation, after the networks it owns. | If you take the first network, check that it's the one you want. |
| 8.4.1 | `create_burst_reporter()` is verified and no longer logs a warning. | Nothing. |
| 8.4.0 | New `EeroClient` wrappers, a new burst body, and a new Thread body. | See [8.3 to 8.4.0](#83-to-840). |
| 8.2.0, 8.3.0 | 8.2.0 adds `get_account()`, `set_preferred_update_hour()`, and `set_hide_5g()`. 8.3.0 adds the last two to `EeroClient`. | Nothing. |
| 8.1.2 | A 2xx body that isn't valid JSON, or isn't a JSON object, raises `EeroAPIException`. Authentication and rate-limit errors carry `status_code`, and rate-limit errors carry `retry_after`. | Catch `EeroAPIException` around reads that might return an unexpected body. |
| 8.1.0 | A client can be entered again after `close()`. The data-usage reads take a per-call `timeout=`. | Nothing. |
| 8.0.6 | `add_to_blacklist()` is verified and no longer logs a warning. | Nothing. |
| 8.0.5 | The default `User-Agent` is a current mobile-app identifier, `DEFAULT_USER_AGENT`. The previous value is `LEGACY_USER_AGENT`. A DHCP mode of `"custom"` is accepted, and network IDs are always handled as strings. | To reproduce older responses, pass `user_agent=LEGACY_USER_AGENT`. See [Client options](/configuration/client-options/#user-agent). |
| 8.0.3 | When the keyring silently fails to save the session, the file fallback now saves it. | Nothing. |

### 8.3 to 8.4.0

Nothing broke. 8.4.0 adds `EeroClient` wrappers for calls that needed `EeroAPI` before, and changes two request bodies.

| New `EeroClient` method | Notes |
|---|---|
| [`create_burst_reporter()`](/reference/client/burst-reporters/#create_burst_reporter) | Refreshes the live usage figures on each device about 12 seconds later. Request at most one burst per minute per network. |
| [`reboot_network()`](/reference/client/networks/#reboot_network) | Restarts every eero. Never retry it. |
| `resend_verification_code()` | Needs a pending `login()`. |
| `clear_auth_data()` | Removes every stored credential record without contacting the API. |
| `add_to_blacklist(mac)`, `remove_from_blacklist(mac_or_device_id)` | `block_device()` and `unblock_device()` are aliases. |
| `set_weekday_bedtime()`, `set_weekend_bedtime()` | Each call **creates** a new scheduled pause. |
| `request_support(request_data)` | Sends the body unchanged. |
| [`set_ipv6_upstream(enabled)`](/reference/client/security/#set_ipv6_upstream) | Writes only upstream IPv6. `set_ipv6()` writes upstream and downstream. |
| `get_eeros_data_usage(network_id=None, *, start, end, cadence)` | A read. |
| `set_network_ad_block(enabled, *, profiles=None)`, `set_network_block_malware(enabled)` | Need Eero Plus. Unverified writes. |

Two behaviors changed:

- `create_burst_reporter()` sends the JSON string `""` as its body, like the other POST requests that take no parameters. The `reporter_data` argument of `BurstReportersAPI.create_burst_reporter()` is deprecated and will be removed in 9.0.0. See [Deprecations and removals](/project/deprecations/#current-deprecations).
- `set_thread_enabled(enabled)` is an alias of `update_thread(thread_enable=enabled)` and sends `{"thread_enable": bool}`. In 8.0.0 through 8.3.0 it sent `{"enabled": bool}`. The write is still unverified.

Checklist:

- Replace calls through `EeroAPI` for the operations above with the `EeroClient` methods.
- Search for `reporter_data` and stop passing it.
- If you expected `set_weekday_bedtime()` or `set_weekend_bedtime()` to replace an existing bedtime, delete the old scheduled pause first. They have only ever created a new one.

## 7.x to 8.0.0

8.0.0 is the largest breaking release. It changes five areas:

- It removes methods that never worked against the API or whose endpoints the API stopped serving.
- It changes several writes to the request forms that the API accepts, and adds 14 domain families.
- It changes how the session token is sent, stored, and refreshed.
- It adds exception classes and the `envelope` and `error_code` attributes.
- It changes the parameters of the data-usage and OUI-check reads.

Most removals had no deprecation window; only `set_device_priority()` (deprecated in 5.0.13) and `ActivityAPI` (deprecated in 6.0.0) warned first. A removed method raises `AttributeError`, and a removed keyword argument raises `TypeError`.

### Removed methods

| Removed | Use instead |
|---|---|
| `set_device_priority()` on `DevicesAPI` and `EeroClient` | Nothing replaces it; it never changed anything. For bandwidth management, turn on SQM with [`set_sqm(True)`](/reference/client/sqm/#set_sqm). |
| `ActivityAPI` and the five `EeroClient.get_activity*()` methods | [`get_insights()`](/reference/client/insights/#get_insights) for category, ad-block, and inspected data, or [`get_data_usage()`](/reference/client/data-usage/#get_data_usage) for bandwidth. |
| `set_ipv6_dns()` on `DnsAPI` and `EeroClient` | [`set_ipv6()`](/reference/client/security/#set_ipv6) for the IPv6 connectivity setting, or [`set_custom_dns_ipv6()`](/reference/client/dns/#set_custom_dns_ipv6) for IPv6 DNS servers. |
| `InsightsAPI.run_insights()`, `OUICheckAPI.run_ouicheck()` | Nothing; the API has no such operations. |
| `SecurityAPI.set_thread()`, and `thread=` on `configure_security()` | [`set_thread_enabled()`](/reference/client/thread/#set_thread_enabled) or [`update_thread()`](/reference/client/thread/#update_thread). |
| `SettingsAPI` and `EeroClient.get_settings()` | [`get_network()`](/reference/client/networks/#get_network); the network envelope carries the same fields. |
| `PasswordAPI` and `EeroClient.get_password()` | `get_network()`. |
| `get_burst_reporters()` on `BurstReportersAPI` and `EeroClient` | Nothing; the resource accepts only POST. Use `create_burst_reporter()`. |

<!-- check-docs: ignore -->
```python
# Before (7.x): these calls did nothing or always failed
await client.set_device_priority("00:00:5e:00:53:01", prioritized=True)
await client.get_activity_history(period="week")
await client.set_ipv6_dns(True)
```

```python
# After (8.0.0 and later)
sqm = ((await client.get_sqm_settings()).get("data") or {}).get("sqm")
if sqm is not True:
    await client.set_sqm(True)

await client.get_insights(
    start="2026-07-01T00:00:00Z",
    end="2026-07-21T00:00:00Z",
    insight_type="blocked",
)

await client.set_ipv6(True)                           # IPv6 connectivity
await client.set_custom_dns_ipv6(["2001:db8::53"])    # IPv6 DNS servers; restarts the mesh
```

### Writes that changed

Several writes now use the path, encoding, and field names that the API accepts. The API accepts unrecognized JSON fields with HTTP 200 and discards them, so a write that returned 200 in 7.x didn't necessarily change anything.

| Write | Before (7.x) | After (8.0.0 and later) |
|---|---|---|
| `set_led()`, `set_led_brightness()` | A JSON body that changed nothing | A form-encoded body to the eero's `led_action` link. Verified. |
| `set_guest_network()` | `set_guest_network(enabled, name=None, password=None)` | `set_guest_network(enabled, name=None, network_id=None)`. Set the password with [`set_guest_password()`](/reference/client/networks/#set_guest_password) and remove it with `clear_guest_password()`. All three are verified. |
| `block_device()` | `block_device(device_id, blocked)` toggled both ways | [`block_device(device_id)`](/reference/client/devices/#block_device) and [`unblock_device(device_id)`](/reference/client/devices/#unblock_device), through the network's block list. |
| SQM | `set_sqm_enabled()`, `configure_sqm()`, `set_sqm_bandwidth()`, `set_sqm_auto()` | Removed. Use [`set_sqm(enabled)`](/reference/client/sqm/#set_sqm); SQM is one on or off setting. |
| Backup internet | `get_backup_network()`, `get_backup_status()`, `set_backup_network()`, `configure_backup_network()` | Removed. Use [`get_backup_internet()`](/reference/client/backup/#get_backup_internet), [`set_backup_internet(enabled)`](/reference/client/backup/#set_backup_internet), `get_cellular_backup_usage()`, and `get_cellular_backup_events()`. |
| Profile schedules | `get_profile_schedule()`, `set_profile_schedule(time_blocks)` | Removed. Scheduled pauses are separate resources: [`get_schedules()`](/reference/client/schedule/#get_schedules), [`create_schedule()`](/reference/client/schedule/#create_schedule), [`update_schedule()`](/reference/client/schedule/#update_schedule), [`delete_schedule()`](/reference/client/schedule/#delete_schedule), and [`clear_profile_schedule()`](/reference/client/schedule/#clear_profile_schedule). |
| Profile content filters | `update_profile_content_filter()`, `update_profile_block_list()`, `get_blocked_applications()`, `set_blocked_applications()` | Removed. Use the DNS-policies methods; see [New families](#new-families). |
| `set_nightlight()` | `brightness=`, `schedule_enabled=`, `schedule_on=`, `schedule_off=`, `ambient_light_enabled=` | [`set_nightlight(eero_id, enabled=None, brightness_percentage=None, schedule=None)`](/reference/client/eeros/#set_nightlight). `set_nightlight_schedule(eero_id, schedule)` and `set_nightlight_brightness(eero_id, brightness_percentage)` set one field each. |
| `reboot_eero()`, `run_speed_test()`, `apply_update()`, network reboot | A different body encoding | A POST with the JSON string `""` to the published link. `apply_update()` restarts every eero. |
| `run_diagnostics()` | An empty POST | A JSON POST with `device=` and `symptom=` when you pass them. |
| `DevicesAPI` methods | A `device_id` parameter | A `mac` parameter. Positional calls still work. The `EeroClient` methods keep `device_id`. |
| `update_reservation()`, `update_forward()` on `EeroAPI` | Built the URL from `network_id` and an ID | `update_reservation(reservation, data, *, network=None)` and the same for forwards. `network=` is needed only when you pass a bare ID. The `EeroClient` methods keep `(id, data, network_id=None)`. |

`set_network_name()`, `set_network_password()`, `clear_network_password()`, and `set_location()` are new or rewritten in 8.0.0. They're unverified writes, and the network writes disconnect devices while they take effect. Other writes that 8.0.0 re-pointed and that aren't verified log a `WARNING` before the SDK sends them.

<!-- check-docs: ignore -->
```python
# Before (7.x)
await client.set_guest_network(True, name="Guest", password="new-guest-password")
await client.block_device("00:00:5e:00:53:01", True)
await client.set_profile_schedule("YOUR-PROFILE-ID", time_blocks=[...])
await client.set_nightlight("YOUR-EERO-ID", brightness=30, schedule_on="22:00", schedule_off="06:00")
```

```python
# After (8.0.0 and later)
await client.set_guest_network(True, name="Guest")
await client.set_guest_password("new-guest-password")

await client.block_device("00:00:5e:00:53:01")
await client.unblock_device("00:00:5e:00:53:01")

await client.create_schedule(
    "YOUR-PROFILE-ID", name="Bedtime", days=["Monday"], start="22:00", end="06:00"
)

await client.set_nightlight("YOUR-EERO-ID", brightness_percentage=30)
```

### Resource links and `parent=`

Every domain method now builds its URL from the links that the API publishes:

- Wherever a method takes a resource ID, it also accepts the resource's `url` path or the full URL on the API host. Bare IDs work as before. A URL on another host raises `EeroValidationException`.
- Every domain method has a keyword-only `parent=` argument that takes an envelope you already hold. `EeroClient` passes its cached envelopes for you.

Through `EeroClient`, a call made while a fresh network envelope is cached uses that envelope's link, which can be on a different API version than before. For details, see [Raw response format](/reference/raw-responses/#the-resources-links).

`get_devices()` gained the keyword-only filters `thread=` and `proxied_node=`, and `delete_reservation()` gained `delete_forwards=`. The link helpers `resolve_link`, `self_url`, `resource_url`, `sub_resource_url`, and `join_api_path` are exported from `eero`; see [Utilities](/reference/utilities/#url-and-id-helpers).

### New families

8.0.0 adds 14 domain families, each with `EeroClient` methods: `entitlements`, `events`, `permissions`, `notifications`, `dns_policies`, `members`, `account`, `dhcp`, `wpa3`, `power_saving`, `ddns`, `backup_access_points`, `subnets`, and `wan`. They're additive. The DNS-policies family replaces the removed profile content-filter methods:

<!-- check-docs: ignore -->
```python
# Before (7.x): never saved
await client.set_blocked_applications("YOUR-PROFILE-ID", ["YOUR-APP-ID"])
```

```python
# After (8.0.0 and later): DNS policies, an Eero Plus feature
await client.block_domain_for_profiles("example.com", profiles=["YOUR-PROFILE-ID"])
await client.block_domain_for_profiles("example.com", profiles=["YOUR-PROFILE-ID"], is_delete=True)
await client.set_profile_blocked_applications("YOUR-PROFILE-ID", ["YOUR-APP-ID"])
apps = await client.get_dns_policy_applications("YOUR-PROFILE-ID")
```

For the content-category flags, which arrived in 8.5.0, see [Profiles and schedules](/guides/profiles-and-schedules/#content-filters-and-blocked-applications).

### Session transport and authentication

`login()`, `verify()`, `logout()`, `set_session_token()`, `clear_session_token()`, and `is_authenticated` keep their signatures, and a session saved by 7.x keeps working. The changes are underneath:

| Before (7.x) | After (8.0.0 and later) |
|---|---|
| The session token was stored in the `aiohttp` cookie jar and sent as the `s=` cookie. | The token is sent as the `X-User-Token` header, only to the Eero API host over HTTPS. The SDK never writes it into the cookie jar. The legacy `s=` cookie is still sent with each request. |
| `login`, `verify`, and `logout` sent JSON bodies. | They send form-encoded bodies. |
| Every request carried `Content-Type: application/json`. | Each request carries `Accept: application/json`, `User-Agent`, and `X-Accept-Language`. `Content-Type` matches the body. |
| Redirects were refused. | Redirects are still refused, and passing `allow_redirects=True` raises `EeroValidationException`. |

Two patterns break:

- **Reading the token from your own `aiohttp` session's cookie jar.** The jar is now empty. Create an `EeroAPI` and call [`await api.auth.get_auth_token()`](/reference/domains/auth/#get_auth_token) instead.
- **Passing credential headers to the transport methods.** A `headers=` value that sets `X-User-Token`, `Cookie`, or `Authorization` raises `EeroValidationException`. Pass the token as `auth_token=` instead; see [Low-level API](/guides/low-level-api/#calling-an-endpoint-the-sdk-does-not-wrap).

`AuthCredentials` lost `refresh_token`, `session_expiry`, `is_session_expired()`, `has_valid_session()`, and `clear_session()`. The SDK has no client-side expiry: `is_authenticated` means only that a token is present. The server reports an invalid token with a 401 response.

### The credential record

The record that the SDK stores in the keyring or the credential file is now:

```json
{"session_id": "...", "schema_version": 2}
```

The first time the SDK loads a record without `schema_version`, it keeps only the token, drops the other fields, and saves the record in the new shape. You don't need to log in again. If your own code reads the credential file, read only `session_id`. If it writes the file, include `"schema_version": 2`; a record without it is treated as an old record and rewritten.

### Session refresh

In 7.x, a refresh requested by the server couldn't succeed. In 8.0.0, the SDK refreshes the session with the session token itself:

- When the server answers with a 401 that carries `error.session.refresh`, the SDK refreshes the session once and replays your request. Concurrent requests share one refresh.
- `refresh_session()` returns `True` on success and `False` on an API error.
- When the refresh endpoint answers 401 with any other error string, the SDK deletes the stored credentials. It keeps them only for a verification error or `error.session.refresh`.

A long-running process can now keep one token indefinitely. Remove any periodic refresh calls that you added. When you catch a final `EeroAuthenticationException`, log in again or set a new token. For details, see [Authentication](/configuration/authentication/#session-lifetime-and-refresh).

### Error classes

The SDK now classifies each error response by its `meta.error` string and status. Every exception carries `envelope`, the unchanged error body, and `error_code`, the `meta.error` string. Messages no longer contain the response body.

| Response | Before (7.x) | After (8.0.0 and later) |
|---|---|---|
| Any 404 | `EeroAPIException` | `EeroNotFoundException`, a subclass of `EeroAPIException` |
| 403 with `error.access.denied` | `EeroAPIException` | `EeroAccessDeniedException`, a subclass of `EeroAPIException` |
| 400 with a validation error string | `EeroAPIException` | `EeroValidationException` with `field == "request"`. It isn't a subclass of `EeroAPIException`. |
| A premium error string, any status | `EeroAPIException` | `EeroPremiumRequiredException` |
| A feature-unavailable error string, any status | `EeroAPIException` | `EeroFeatureUnavailableException` |
| `error.app.version.blocked`, any status | `EeroAPIException` | `EeroClientBlockedException`, new |
| `error.rate.limit` with a status other than 429 | `EeroAPIException` | `EeroRateLimitException` |
| Any 401 | `EeroAuthenticationException` | Unchanged |

Matching text in the message no longer works. Branch on the class and `error_code`:

```python
# Before (7.x)
try:
    await client.get_device("00:00:5e:00:53:01")
except EeroAPIException as err:
    if "error.session.expired" in str(err):
        ...
    if err.status_code == 404:
        ...
```

```python
# After (8.0.0 and later)
try:
    await client.get_device("00:00:5e:00:53:01")
except EeroNotFoundException:
    print("No such device")
except EeroAuthenticationException as err:
    if err.error_code == "error.session.expired":
        print("Log in again")
except EeroValidationException as err:  # API 400 validation errors arrive here
    print(err.error_code, err.envelope)
except EeroAPIException as err:
    print(err.status_code, err.error_code, err.envelope)
```

To branch on the meaning of an error string, use `classify_error_code()`; see [Error catalog](/reference/errors/).

### Retries and new constructor options

The SDK never retries a write. 8.0.0 adds three keyword-only constructor options to `EeroClient` and `EeroAPI`:

```python
EeroClient(
    send_legacy_cookie=True,  # also send the token as the legacy s= cookie
    accept_language="en-US",  # the X-Accept-Language header
    get_retries=0,            # extra attempts for a GET that fails with a network error, timeout, or 5xx
)
```

:::caution[These three options reach only authentication requests in 8.5.3]
In 8.5.3, `send_legacy_cookie`, `accept_language`, and `get_retries` apply only to login, verification, resending the code, logout, and session refresh. Every data request sends the legacy cookie and `X-Accept-Language: en-US`, and is never retried. For details, see [Client options](/configuration/client-options/#options-at-a-glance).
:::

8.0.5 added a fourth option, `user_agent`, which applies to every request.

### Data usage

The data-usage endpoints accept query parameters only. The `payload` and `resource` arguments are gone; `start`, `end`, and `cadence` are required keyword arguments, and `timezone` is optional.

<!-- check-docs: ignore -->
```python
# Before (7.x)
await client.get_data_usage(payload={"resource": "network"})
```

```python
# After (8.0.0 and later)
await client.get_data_usage(
    start="2026-07-01T00:00:00Z",
    end="2026-07-21T00:00:00Z",
    cadence="daily",  # or "hourly"
    timezone="UTC",   # optional IANA time zone name
)
```

Each former `resource` value is now its own method, such as `get_data_usage_breakdown()`, `get_devices_data_usage()`, and `get_profile_data_usage()`. For the full list, see [Data usage](/reference/client/data-usage/). An invalid `cadence` raises `EeroValidationException` before the SDK sends a request.

### OUI check

The API returns 404 for the OUI check unless the request includes an eero's serial number and firmware version, so the old one-argument call never returned data. Take both values from the eero's envelope:

<!-- check-docs: ignore -->
```python
# Before (7.x): always raised EeroAPIException (404)
await client.get_ouicheck()
```

```python
# After (8.0.0 and later)
await client.get_ouicheck(serial="YOUR-EERO-SERIAL", version="YOUR-EERO-FIRMWARE-VERSION")
```

### Removed constants

| Removed from `eero.const` | Use instead |
|---|---|
| `DEFAULT_HEADERS` | `DEFAULT_USER_AGENT` for the `User-Agent` string. The SDK builds headers for each request. |
| `REFRESH_ENDPOINTS`, `ACCOUNT_REFRESH_ENDPOINT` | `LOGIN_REFRESH_ENDPOINT`, the only refresh path |
| `SESSION_TOKEN_KEY`, `REFRESH_TOKEN_KEY` | Nothing. `CREDENTIAL_SCHEMA_VERSION` is the only storage constant. |
| `MAX_ERROR_BODY_CHARS` | Nothing. Read `err.envelope`. |

### Checklist for 8.0.0

- Search for each removed method in [Removed methods](#removed-methods) and [Writes that changed](#writes-that-changed), and replace it.
- Search for `set_guest_network(` with `password=`, `block_device(` with a second argument, and `set_nightlight(` with the old keyword arguments.
- Search for `device_id=` passed by keyword to an `EeroAPI` devices method, and rename it to `mac=`.
- Search for `session_expiry`, `refresh_token`, `is_session_expired`, `has_valid_session`, and `clear_session(`, and remove them.
- Search for `str(err)` or `err.message` used to detect an error, and switch to `err.error_code` or the exception class.
- Wherever you catch `EeroAPIException` to handle a 400, also catch `EeroValidationException`.
- Search for `X-User-Token`, `Cookie`, `Authorization`, and `allow_redirects` in arguments you pass to the transport methods, and remove them.
- Search for imports of the removed constants.
- Pass `start=`, `end=`, and `cadence=` to `get_data_usage(`, and `serial=` and `version=` to `get_ouicheck(`.
- In long-running processes, remove any periodic refresh calls.
- Audit any code that depended on `set_led()` or `set_led_brightness()`. The 7.x writes changed nothing, so that code has never had an effect.
- Make every settings write conditional: read the value, compare it, and write only when it differs. See [Network settings](/guides/network-settings/#the-safe-write-pattern).

## 6.x to 7.0.0: DNS writes take effect

Read this section even if you don't think you use DNS.

Before 7.0.0, the DNS writes sent fields that the API doesn't have. The API accepted them with HTTP 200 and discarded them, so these methods changed nothing in every release before 7.0.0:

- `set_custom_dns()`
- `clear_custom_dns()`
- `set_dns_mode()`
- `set_dns_caching()`

From 7.0.0, they change your network's DNS configuration, and every DNS write restarts every eero on the network.

:::danger[Review DNS call sites before you upgrade]
Code that called these methods on a schedule did nothing before 7.0.0. After the upgrade, each call restarts the whole mesh. Make every DNS write conditional on the current value before you upgrade, and never retry a DNS write.
:::

| Before (6.x), never applied | After (7.0.0 and later) |
|---|---|
| `set_custom_dns()` dropped servers after the second | Raises `EeroValidationException` for more than two servers in one address family. |
| `set_dns_mode("auto")` sent an empty server list | Sets the mode to automatic and keeps the stored servers. |
| An unknown mode returned a made-up `{"meta": {"code": 400}}` | Raises `EeroValidationException`. |
| `set_dns_mode("cloudflare")`, `"google"`, or `"opendns"` used servers hard-coded in the SDK | Removed. Use the providers listed in `data.dns.default_test_servers` on the network. |

7.0.0 also rejects malformed addresses, addresses of the wrong family, and zone-scoped addresses before it sends a request.

7.0.0 adds IPv6 DNS. IPv4 and IPv6 each have their own mode and at most two servers:

```python
# Both families in one write, which restarts the mesh once
await client.set_custom_dns(["192.0.2.53", "192.0.2.54", "2001:db8::53", "2001:db8::54"])

# One family at a time, leaving the other unchanged
await client.set_custom_dns_ipv4(["192.0.2.53", "192.0.2.54"])
await client.set_custom_dns_ipv6(["2001:db8::53"])

# Back to automatic for IPv6; the stored servers are kept
await client.clear_custom_dns(family="ipv6")

# Turn the stored servers back on for both families
await client.set_dns_mode("custom")
```

The real response fields are `data.dns.mode`, `data.dns.custom.ips`, `data.dns.caching`, `data.ipv6.name_servers.mode`, and `data.ipv6.name_servers.custom`. The fields `custom_dns`, `dns_caching`, and `dns_servers` don't exist. The API stores IPv6 addresses fully expanded, so compare addresses with the `ipaddress` module. For complete examples, see [Network settings](/guides/network-settings/#dns).

Checklist:

- Audit every call to `set_custom_dns`, `set_dns_mode`, `clear_custom_dns`, and `set_dns_caching`. They now take effect and restart the mesh.
- Catch `EeroValidationException` around DNS writes that take user input.
- Replace calls that pass more than two servers for one family.
- Replace the `"cloudflare"`, `"google"`, and `"opendns"` modes with addresses from `default_test_servers`.
- Replace reads of `custom_dns`, `dns_caching`, and `dns_servers` with the real fields.
- Replace `set_ipv6_dns()`, which never set DNS servers, with `set_custom_dns_ipv6()`. 8.0.0 removed `set_ipv6_dns()`.

## 5.x to 6.0.0: insights parameters

Two changes:

- **`get_insights()` requires keyword-only parameters.** The API always required `start`, `end`, and `insight_type`, so a call without them already failed with HTTP 400. `cadence` is optional on `get_insights()` and defaults to `"daily"`.
- **`ActivityAPI` is deprecated.** The API removed its endpoints, which now return 404. 8.0.0 removed it.

<!-- check-docs: ignore -->
```python
# Before (5.x): failed with HTTP 400
await client.get_insights()
```

```python
# After (6.0.0 and later)
await client.get_insights(
    start="2026-07-01T00:00:00Z",
    end="2026-07-21T00:00:00Z",
    insight_type="blocked",  # or "adblock" or "inspected"
    cadence="daily",         # optional; "hourly" or "daily"
)
```

Checklist:

- Add `start=`, `end=`, and `insight_type=` to every `get_insights()` call.
- Replace `ActivityAPI` and `get_activity*()` calls with `get_insights()` or the data-usage methods.

## 4.x to 5.0.0: preferred network on `EeroAPI` removed

`EeroAPI.set_preferred_network()` and `EeroAPI.preferred_network_id`, deprecated in 4.7.0, are removed. They never affected any domain call. `EeroClient.set_preferred_network()` and `EeroClient.preferred_network_id` are unchanged and supported.

<!-- check-docs: ignore -->
```python
# Before (4.x): looked like it worked, but did nothing
api = EeroAPI()
api.set_preferred_network("YOUR-NETWORK-ID")
```

```python title="preferred_network.py"
# After (5.0.0 and later)
import asyncio

from eero import EeroAPI, EeroClient


async def main() -> None:
    # EeroAPI: pass the network ID on every call
    async with EeroAPI() as api:
        await api.networks.get_network("YOUR-NETWORK-ID")

    # EeroClient: set a preferred network on the instance
    async with EeroClient() as client:
        client.set_preferred_network("YOUR-NETWORK-ID")
        await client.get_network()


asyncio.run(main())
```

Checklist:

- Search for `set_preferred_network(` and `preferred_network_id` on `EeroAPI` instances. They raise `AttributeError` now.
- Switch to `EeroClient`, or pass `network_id` to every `EeroAPI` domain call.

## 3.x to 4.0.0: preferred network no longer stored

The SDK no longer stores the preferred network with the credentials. `AuthCredentials` lost `preferred_network_id`, and `AuthAPI` lost the `preferred_network_id` property and `save_preferred_network()`. The preferred network now lives in memory, on one client instance.

```python
# After (4.0.0 and later): the choice lasts only as long as this client
async with EeroClient() as client:
    client.set_preferred_network("YOUR-NETWORK-ID")
    ...  # store "YOUR-NETWORK-ID" in your own configuration if you need it next time
```

Checklist:

- Don't expect the preferred network to survive a restart of your process.
- To remember a network between runs, store its ID in your application's configuration.
- Remove calls to `save_preferred_network()`.

## 2.x to 3.0.0: credential field renamed

The stored credential field `user_token` became `session_id`. The SDK converts an old record when it loads it, so you don't need to log in again.

Checklist:

- If your own code reads the credential file, read `session_id` instead of `user_token`. Since 8.0.0, the record is `{"session_id": ..., "schema_version": 2}`.

## 1.x to 2.0.0: raw responses

2.0.0 removed the `eero.models` module and its model classes. Every method returns the API's raw `{"meta": ..., "data": ...}` envelope. Fields keep their API names, and status values aren't normalized.

| Before (1.x) | After (2.0.0 and later) |
|---|---|
| `from eero.models import Network` | Delete the import; the module doesn't exist. |
| `network.name` | `network.get("name")` |
| `network.public_ip` | `network.get("wan_ip")`, the field's name in the API |
| `network.status`, a normalized value | `network.get("status")`, the raw string, such as `"connected"` |
| `for network in await client.get_networks():` | Read the list from `data`; see [The networks listing](/reference/raw-responses/#the-networks-listing). |

<!-- check-docs: ignore -->
```python
# Before (1.x)
for network in await client.get_networks():
    print(network.name, network.status)
```

```python title="list_networks.py"
# After (2.0.0 and later)
import asyncio
from typing import Any

from eero import EeroClient


def network_list(response: dict[str, Any]) -> list[dict[str, Any]]:
    data = response.get("data") or {}
    if isinstance(data, list):
        return data
    items = data.get("networks") or data.get("data") or []
    if isinstance(items, dict):  # {"count": N, "data": [...]}
        items = items.get("data") or []
    return items if isinstance(items, list) else []


async def main() -> None:
    async with EeroClient() as client:
        for network in network_list(await client.get_networks()):
            print(network.get("name"), network.get("status"))


asyncio.run(main())
```

`EeroNetworkStatus` and `EeroDeviceStatus` still exist in `eero.const`, but they aren't exported from `eero`, and the SDK doesn't convert any field into them.

Checklist:

- Delete every `from eero.models import` line.
- Replace attribute access on results with dictionary access.
- Read lists from `data` instead of iterating the response. Iterating the response yields the keys `"meta"` and `"data"`.
- Replace renamed fields, such as `public_ip`, with the API's names, such as `wan_ip`.

## Related

- [Deprecations and removals](/project/deprecations/): what is deprecated now, and when each symbol was removed.
- [Raw response format](/reference/raw-responses/): the envelope that every method returns.
- [Exceptions](/reference/exceptions/): the exception classes and their attributes.
