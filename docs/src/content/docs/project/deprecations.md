---
title: Deprecations and removals
description: The eero-api symbols that are deprecated in 8.5.3 and when they will be removed, plus the history of every symbol removed since 2.0.0 and what replaces it.
---

Find out which parts of eero-api are deprecated, when they will be removed, and what replaced each symbol that was removed. If an upgrade gives you an `AttributeError`, `ImportError`, or `TypeError`, check the [removal history](#removal-history) before you report a bug.

## Deprecation policy

- A deprecated symbol keeps working until the major version named in its warning.
- A deprecated symbol emits a `DeprecationWarning` that names the release that removes it.
- Removals happen only in major releases. Some removals in 8.0.0 had no deprecation period, because the methods had never worked against the API.

Python hides `DeprecationWarning` by default outside `__main__`. To see the warnings while you test, run Python with `-W error::DeprecationWarning`, or add `filterwarnings = ["error::DeprecationWarning"]` to your pytest configuration.

## Current deprecations

| Symbol | Deprecated in | Removed in | Replacement |
|---|---|---|---|
| The `reporter_data` argument of `BurstReportersAPI.create_burst_reporter()` | 8.4.0 | 9.0.0 | Call it without the argument, or call [`EeroClient.create_burst_reporter()`](/reference/client/burst-reporters/#create_burst_reporter). Both send the JSON string `""` as the body. |

When you pass any `reporter_data` value other than `None`, the SDK emits a `DeprecationWarning`. Until 9.0.0, it still sends a non-empty value as the JSON body, and logs a `WARNING` because that request isn't verified; it ignores an empty value. The API operation takes no body. `EeroClient.create_burst_reporter()` has no `reporter_data` argument, so code that uses `EeroClient` isn't affected.

```python title="burst.py"
import asyncio

from eero import EeroAPI


async def main() -> None:
    async with EeroAPI() as api:
        # Deprecated: await api.burst_reporters.create_burst_reporter("YOUR-NETWORK-ID", {...})
        await api.burst_reporters.create_burst_reporter("YOUR-NETWORK-ID")


asyncio.run(main())
```

## Removal history

Each removed symbol now raises the error in the table. For before-and-after code, follow the link to the [migration guide](/project/migration/).

### Removed in 8.0.0

Except for the two symbols marked as deprecated, the SDK removed these symbols without a deprecation period, because they never worked against the current API or the API stopped serving them. For code changes, see [7.x to 8.0.0](/project/migration/#7x-to-800).

| Removed | Error | Replacement |
|---|---|---|
| `set_device_priority()` on `DevicesAPI` and `EeroClient`, deprecated in 5.0.13 | `AttributeError` | None; the API has no device priority. For bandwidth management, use [`set_sqm()`](/reference/client/sqm/#set_sqm). |
| `ActivityAPI` and `EeroClient.get_activity()`, `get_activity_clients()`, `get_activity_for_device()`, `get_activity_history()`, and `get_activity_categories()`, deprecated in 6.0.0 | `AttributeError` | [`get_insights()`](/reference/client/insights/#get_insights) or the [data-usage methods](/reference/client/data-usage/) |
| `set_ipv6_dns()` on `DnsAPI` and `EeroClient` | `AttributeError` | [`set_ipv6()`](/reference/client/security/#set_ipv6) for IPv6 connectivity, or [`set_custom_dns_ipv6()`](/reference/client/dns/#set_custom_dns_ipv6) for IPv6 DNS servers |
| `InsightsAPI.run_insights()` | `AttributeError` | None; the API has no such operation. |
| `OUICheckAPI.run_ouicheck()` | `AttributeError` | None; the API has no such operation. |
| `SecurityAPI.set_thread()` | `AttributeError` | [`set_thread_enabled()`](/reference/client/thread/#set_thread_enabled) or [`update_thread()`](/reference/client/thread/#update_thread) |
| The `thread=` argument of `configure_security()` | `TypeError` | The Thread methods above |
| `SettingsAPI` and `EeroClient.get_settings()` | `AttributeError` | [`get_network()`](/reference/client/networks/#get_network); the network envelope carries the same fields. |
| `PasswordAPI` and `EeroClient.get_password()` | `AttributeError` | `get_network()` |
| `get_burst_reporters()` on `BurstReportersAPI` and `EeroClient` | `AttributeError` | None; the resource accepts only POST. Use `create_burst_reporter()`. |
| `set_sqm_enabled()`, `set_sqm_bandwidth()`, `configure_sqm()`, and `set_sqm_auto()` | `AttributeError` | [`set_sqm(enabled)`](/reference/client/sqm/#set_sqm); SQM is one on or off setting. |
| `get_backup_network()`, `get_backup_status()`, `set_backup_network()`, and `configure_backup_network()` | `AttributeError` | [`get_backup_internet()`](/reference/client/backup/#get_backup_internet), [`set_backup_internet()`](/reference/client/backup/#set_backup_internet), `get_cellular_backup_usage()`, and `get_cellular_backup_events()` |
| `update_profile_content_filter()`, `update_profile_block_list()`, `get_blocked_applications()`, and `set_blocked_applications()` | `AttributeError` | The [DNS-policies methods](/reference/client/dns-policies/), such as `block_domain_for_profiles()`, `set_profile_blocked_applications()`, and `set_profile_content_filters()` |
| `get_profile_schedule()` and `set_profile_schedule()` | `AttributeError` | The [schedule methods](/reference/client/schedule/): `get_schedules()`, `create_schedule()`, `update_schedule()`, `delete_schedule()`, and `clear_profile_schedule()` |
| `refresh_token` and `session_expiry` on `AuthCredentials`, and `is_session_expired()`, `has_valid_session()`, and `clear_session()` | `AttributeError` | None. The SDK has no refresh token or client-side expiry; `is_authenticated` means that a token is present. |
| `DEFAULT_HEADERS`, `REFRESH_ENDPOINTS`, `ACCOUNT_REFRESH_ENDPOINT`, `SESSION_TOKEN_KEY`, `REFRESH_TOKEN_KEY`, and `MAX_ERROR_BODY_CHARS` in `eero.const` | `ImportError` | `DEFAULT_USER_AGENT`, `LOGIN_REFRESH_ENDPOINT`, and `CREDENTIAL_SCHEMA_VERSION`. Nothing replaces the others. |

These signatures changed in 8.0.0. The old calls raise `TypeError`, except where the table says otherwise:

| Old signature | New signature |
|---|---|
| `set_guest_network(enabled, name=None, password=None)` | `set_guest_network(enabled, name=None, network_id=None)`, plus `set_guest_password(password)` and `clear_guest_password()` |
| `block_device(device_id, blocked)` | `block_device(device_id)` and `unblock_device(device_id)`. On `EeroClient`, an old call doesn't raise: the second positional argument binds to `network_id`. Search your code for these calls. |
| `set_nightlight(..., brightness=, schedule_enabled=, schedule_on=, schedule_off=, ambient_light_enabled=)` | `set_nightlight(eero_id, enabled=None, brightness_percentage=None, schedule=None)` |
| `set_nightlight_schedule(enabled, on_time, off_time)` | `set_nightlight_schedule(eero_id, schedule)` |
| `get_data_usage(network_id, payload, resource)` | `get_data_usage(network_id=None, *, start, end, cadence, timezone=None)`, plus one method for each former `resource` value |
| `get_ouicheck(network_id)` | `get_ouicheck(network_id=None, *, serial, version)` |
| The `device_id` parameter of `DevicesAPI` methods | `mac`. The `EeroClient` methods keep `device_id`. |

### Removed in 7.0.0

| Removed | Error | Replacement |
|---|---|---|
| The `"cloudflare"`, `"google"`, and `"opendns"` modes of `set_dns_mode()` | `EeroValidationException` | Pass the addresses of a provider from `data.dns.default_test_servers` to [`set_custom_dns()`](/reference/client/dns/#set_custom_dns). See [6.x to 7.0.0](/project/migration/#6x-to-700-dns-writes-take-effect). |

### Removed in 5.0.0

| Removed | Error | Replacement |
|---|---|---|
| `EeroAPI.set_preferred_network()` and `EeroAPI.preferred_network_id`, deprecated in 4.7.0 | `AttributeError` | [`EeroClient.set_preferred_network()`](/reference/eero-client/#set_preferred_network), or pass `network_id` to each `EeroAPI` call. See [4.x to 5.0.0](/project/migration/#4x-to-500-preferred-network-on-eeroapi-removed). |

`EeroClient.set_preferred_network()` and `EeroClient.preferred_network_id` were never deprecated and remain supported.

### Removed in 4.0.0

| Removed | Error | Replacement |
|---|---|---|
| `AuthCredentials.preferred_network_id`, `AuthAPI.preferred_network_id`, and `AuthAPI.save_preferred_network()` | `AttributeError` | Store the network ID in your own configuration, and set it on each client with `set_preferred_network()`. See [3.x to 4.0.0](/project/migration/#3x-to-400-preferred-network-no-longer-stored). |

### Removed in 2.0.0

| Removed | Error | Replacement |
|---|---|---|
| The `eero.models` module and its model classes | `ImportError` (`ModuleNotFoundError`) | Read the raw dictionaries; see [Raw response format](/reference/raw-responses/) and [1.x to 2.0.0](/project/migration/#1x-to-200-raw-responses). |
| `EeroNetworkStatus` and `EeroDeviceStatus` as top-level exports | `ImportError` from `eero` | They still exist in `eero.const`, but the SDK no longer converts any field into them. Compare the raw strings instead. |

## Related

- [Migration guide](/project/migration/): before-and-after code for every breaking release.
- [Changelog](https://github.com/fulviofreitas/eero-api/blob/master/CHANGELOG.md): every change in every release.
- [Reference overview](/reference/overview/#versioning-and-deprecations): how versions and deprecations work.
