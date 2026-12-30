---
title: Troubleshooting
description: Causes and fixes for eero-api failures, indexed by the exact exception message or symptom, covering installation, login and sessions, network selection, requests, Python errors, DNS writes, and logging.
---

Find the exception message or symptom in the headings on this page. Each entry gives the cause and the fix.

A traceback prints the full class path, for example `eero.exceptions.EeroException: No network ID provided and no preferred network set`. The headings on this page omit the `eero.exceptions.` prefix. If no entry matches, turn on [logging](/guides/logging-and-redaction/) for the `eero` logger and check the exception's `error_code` attribute.

## Installation

### `ModuleNotFoundError: No module named 'eero'`

**Cause:** the package isn't installed in the environment that runs your script. The package is installed as `eero-api` and imported as `eero`.

**Fix:** install it in that environment:

```bash
pip install eero-api
```

To confirm, run `python -c "import eero; print(eero.__version__)"`. See [Installation](/installation/).

### "operation not permitted" when you activate a virtual environment on macOS

**Cause:** macOS quarantine attributes on the environment's files.

**Fix:** run `xattr -cr venv` on the environment directory. See [Installation](/installation/).

### Keyring errors on a server or in a container

**Cause:** headless systems often have no keyring service.

**Fix:** use a credential file instead of the keyring:

```python
EeroClient(use_keyring=False, cookie_file="~/.config/eero/session.json")
```

See [Installation](/installation/).

## Login and session

### `EeroAuthenticationException: Not authenticated`

**Cause:** the client has no session token when it sends a request. Either of these is true:

- You called a method before you entered the client with `async with` (or `__aenter__()`). The client loads stored credentials only when you enter it.
- No session token is stored. `client.is_authenticated` is `False`.

**Fix:**

1. Use the client inside `async with EeroClient() as client:`.
2. If `client.is_authenticated` is still `False`, log in with `login()` and `verify()`. See [Authentication](/configuration/authentication/).

### `RuntimeError: ClientSession not initialized. Use 'async with' context manager or call __aenter__() to initialize the session.`

**Cause:** the client has a session token, for example after `set_session_token()`, but you sent a request before you entered the client, so the HTTP session doesn't exist yet.

**Fix:** use the client inside `async with`, or call `await client.__aenter__()` first and `await client.close()` when you finish.

### `EeroAuthenticationException: error.session.expired`

The same entry applies to `error.session.invalid` and `error.session.revoked`.

**Cause:** the server rejected the stored session token. `is_authenticated` only means that a session token is stored. The server decides whether it's still valid. When the server asks for a refresh (`error.session.refresh`), the SDK refreshes the session and replays the request for you, so you don't see that string.

**Fix:** check `err.error_code`, then log in again:

```python title="relogin.py"
import asyncio

from eero import EeroAuthenticationException, EeroClient


async def main() -> None:
    async with EeroClient() as client:
        try:
            await client.get_networks()
        except EeroAuthenticationException as err:
            print(f"Session rejected: {err.error_code}")
            await client.clear_session_token()
            await client.login("you@example.com")
            await client.verify(input("Verification code: ").strip())
            await client.get_networks()


asyncio.run(main())
```

### `EeroAuthenticationException: No session token available. Login first.`

**Cause:** you called `verify()` or `resend_verification_code()` when no login was pending.

**Fix:** call `login()` first, then `verify()` with the verification code, on the same client instance.

### `EeroAuthenticationException: Login failed: ...`

**Cause:** the server rejected the `login()` request. The SDK raises every `login()` failure as `EeroAuthenticationException`, including an email address or phone number that the server rejects as malformed. A rate limit is the only exception: it raises `EeroRateLimitException`.

**Fix:** read `err.error_code` for the server's error string, such as `error.form.email.malformed`, and correct the identifier. For the list of error strings, see [Error catalog](/reference/errors/).

### `EeroValidationException: Validation error for 'token': must be a non-empty string`

**Cause:** you passed an empty value or a non-string to `set_session_token()`. A value that isn't printable ASCII raises `Validation error for 'token': header value must be printable ASCII with no CR/LF` instead.

**Fix:** pass the session token as a non-empty string. If you read it from a file or an environment variable, remove surrounding whitespace with `.strip()`.

### I have to log in on every run

**Cause:** the SDK doesn't save the session token anywhere durable. Either of these is true:

- You created `EeroClient(use_keyring=False)` without `cookie_file`. The session token is held in memory only, and it's lost when the process exits. The SDK reports no error.
- The keyring accepted the save but didn't keep the session token. After `verify()`, `client.credentials_persisted` is `False`.

**Fix:** keep the keyring enabled, pass a `cookie_file`, or both. See [Session persistence](/configuration/session-persistence/).

### My account signs in with Amazon

**Cause:** accounts that use Sign in with Amazon can't log in through the SDK.

**Fix:** create a standard Eero account with an email address or phone number, invite it as an admin of your network from the Eero app, and log in with that account. See [Authentication](/configuration/authentication/).

## Networks

### `EeroException: No network ID provided and no preferred network set`

**Cause:** the method that you called doesn't auto-discover a network, you didn't pass `network_id`, and no preferred network is set.

**Fix:** do one of the following:

- Call `await client.get_networks()` once first. It sets the preferred network to your first network.
- Call `client.set_preferred_network("YOUR-NETWORK-ID")`.
- Pass `network_id="YOUR-NETWORK-ID"` to the method.

See [Network ID resolution](/reference/eero-client/#network-id-resolution).

### `get_networks()` finds no networks

**Cause:** usually, the code checks the wrong object. The response is an envelope, never a bare list, so `if not response:` is never true. The list is inside `data`, and its shape varies.

**Fix:** read the list from `response["data"]`. The [Networks guide](/guides/networks/) shows how to handle every shape.

If the list really is empty:

- `EeroClient.get_networks()` already falls back to the networks on the account record when `/networks` is empty, and it includes networks that you administer as an invited admin.
- `EeroAPI.networks.get_networks()` doesn't do either. An account that is only an invited admin sees an empty list there. Use `EeroClient.get_networks()` instead.
- If the account lookup fails, for example with a rate limit, `get_networks()` raises that exception instead of returning an empty list.

### The call acted on the wrong network

**Cause:** on an account with several networks, automatic selection uses the first network that the API lists.

**Fix:** choose a network explicitly with `client.set_preferred_network()`, or pass `network_id=` on every call. See [Network targeting and caching](/guides/targeting-and-caching/).

### A write sent my network ID as the setting value

**Cause:** on `EeroClient`, `network_id` is always an optional trailing argument. When you pass it by position, it binds to the first parameter instead, and not every method detects the mistake:

```python
await client.set_upnp(network_id)                    # wrong: enabled=<the ID string>
await client.set_upnp(True, network_id=network_id)   # right
```

**Fix:** always pass `network_id=` by keyword on `EeroClient`. On `EeroAPI`, the order is the opposite: `network_id` comes first. See [Low-level EeroAPI](/guides/low-level-api/).

### `EeroValidationException: Validation error for 'id': must be a single path segment identifier`

**Cause:** you passed a bare ID that isn't a valid single path segment. A valid ID starts with a letter or digit, contains only letters, digits, `.`, `_`, `:`, and `-`, and doesn't contain `..`. The SDK raises this exception before it sends any request.

**Fix:** pass the ID exactly as it appears in an API response. To extract the ID from a resource's `url` field, use [`id_from_url()`](/reference/utilities/#id_from_url).

## Requests

### `EeroTimeoutException: Request timed out`

**Cause:** the request exceeded the 30-second overall timeout or the 10-second read timeout. No constructor option changes these values.

**Fix:** the data-usage reads accept a per-call `timeout=` argument. For other reads on a slow connection, retry with backoff in your own code. See [Error handling](/guides/error-handling/).

### `EeroNetworkException: Network error: ...`

**Cause:** `aiohttp` raised `aiohttp.ClientError`, for example for a DNS lookup failure, a refused or reset connection, or a TLS error. The text after `Network error: ` is the `aiohttp` error text, and the original error is in `err.__cause__`.

**Fix:** check the host's network connection. Retry reads in your own code. Don't retry writes in a loop. See [Error handling](/guides/error-handling/).

### `EeroRateLimitException`

The message is usually `error.rate.limit` or `unrecognised error string`.

**Cause:** you exceeded the cloud's request limit. The limit isn't published. Plan for about 100 requests a minute.

**Fix:**

- Rely on the `EeroClient` cache. Don't pass `refresh_cache=True` on every iteration.
- Reuse one client instead of creating a client per request.
- Fetch lists instead of single items.
- If `err.retry_after` isn't `None`, wait at least that many seconds before the next request.

See [Error handling](/guides/error-handling/).

### `EeroPremiumRequiredException`

**Cause:** the feature needs an Eero Plus subscription. The API returned an error string in the `PREMIUM` group, such as `error.premium.user_not_subscribed`.

**Fix:** use a network with an Eero Plus subscription. Some premium writes return 200 and change nothing instead of raising, so read the value back after every write.

### A write returned 200 but nothing changed

**Cause:** a 200 response means that the API accepted the request, not that it changed anything. The API ignores fields that it doesn't recognize and still returns 200.

**Fix:** confirm every write by reading the value back. Known cases:

- [`set_device_labels()`](/reference/client/devices/#set_device_labels) returns 200 and changes nothing. Don't rely on it.
- `pause_device()` and `set_device_nickname()` take effect only on a newer API version, which the SDK already uses. If you send these writes yourself through the [transport methods](/reference/eero-api/#inherited-transport-methods), use the SDK methods instead.

## Python errors

### `ImportError: cannot import name 'EeroAuthenticationError'`

**Cause:** every exception class name ends in `Exception`, not `Error`.

**Fix:** import the class from the right column. The SDK doesn't define any of the names in the left column:

| Name that doesn't exist | Class to use |
|---|---|
| `EeroError` | `EeroException` |
| `EeroAuthError`, `EeroAuthenticationError` | `EeroAuthenticationException` |
| `EeroAPIError` | `EeroAPIException` |
| `EeroRateLimitError` | `EeroRateLimitException` |
| `EeroTimeoutError` | `EeroTimeoutException` |
| `EeroNetworkError` | `EeroNetworkException` |
| `EeroValidationError` | `EeroValidationException` |
| `EeroNotFoundError` | `EeroNotFoundException` |
| `EeroForbiddenError`, `EeroForbiddenException` | `EeroAccessDeniedException` |

See [Exceptions](/reference/exceptions/).

### `ModuleNotFoundError: No module named 'eero.models'`

**Cause:** version 2.0.0 removed `eero.models`.

**Fix:** read fields from the dictionary that each method returns. See [Raw response format](/reference/raw-responses/) and the [Migration guide](/project/migration/).

### `AttributeError: 'dict' object has no attribute 'name'`

**Cause:** responses are dictionaries, not objects.

**Fix:** use `response["data"]["name"]` or `response["data"].get("name")`, not attribute access.

### `TypeError: __init__() got an unexpected keyword argument`

**Cause:** you passed an argument that `EeroClient` doesn't accept. `EeroClient` accepts `session`, `cookie_file`, `use_keyring`, and `cache_timeout`, and the keyword-only `send_legacy_cookie`, `accept_language`, `user_agent`, and `get_retries`. It has no `timeout`, `config_path`, or `session_token` argument, and no `connect()` method.

**Fix:** remove the argument. To supply a session token, call `set_session_token()` inside the client context. See [Client options](/configuration/client-options/).

### `except EeroAPIException` doesn't catch some errors

**Cause:** `EeroRateLimitException` and `EeroValidationException` aren't subclasses of `EeroAPIException`.

**Fix:** add `except` clauses for these two classes, or catch `EeroException`. See [Exceptions](/reference/exceptions/).

### Matching on `str(err)` stopped working

**Cause:** exception messages never contain the response body, and the SDK normalizes recognized error strings to lowercase.

**Fix:** branch on the exception class or on `err.error_code`, which holds the API's error string exactly as sent. Read `err.envelope` for the full error body.

### `DeprecationWarning: The reporter_data parameter of create_burst_reporter is deprecated and will be removed in 9.0.0; the API operation takes no body.`

**Cause:** you passed `reporter_data` to `EeroAPI.burst_reporters.create_burst_reporter()`.

**Fix:** call the method without `reporter_data`. See [Deprecations and removals](/project/deprecations/).

## DNS

### The whole network went down after a DNS change

**Cause:** a DNS write restarts every eero on the network a few minutes after the API accepts it. All clients lose Wi-Fi and internet access until the mesh is back. The Eero app does the same when you apply a DNS change.

**Fix:**

- Read the current settings first, compare, and skip the write when nothing changed. Otherwise, a scheduled job restarts the network on every run.
- Never retry a DNS write in a loop. Repeated writes queue repeated restarts, and the network might not recover until they stop.
- To confirm the restart, check `last_reboot` and `uptime.since_last_reboot_s` in `get_eeros(refresh_cache=True)`.

See [Network settings](/guides/network-settings/).

### The DNS servers that I read back don't match what I wrote

**Cause:** one of these:

- The API stores IPv6 addresses fully expanded. For example, `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`.
- The API keeps custom servers when custom DNS is off. `dns.custom.ips` still lists your servers when `dns.mode` is `automatic`.

**Fix:** compare addresses with `ipaddress.ip_address()`, never as strings. To see which servers are in use, check `dns.mode`. For the ISP resolvers, check `dns.parent.ips`.

### I cleared custom DNS and want my servers back

**Cause:** `clear_custom_dns()` switches the mode to automatic and keeps the stored servers.

**Fix:** call `set_dns_mode("custom")`. It turns the stored servers back on without retyping them.

### `EeroValidationException` from a DNS method

**Cause:** the SDK checks DNS input before it sends the request. It allows at most two servers per address family, only valid addresses, and only addresses of the right family for the family-specific methods. It also rejects an empty list. Typical messages end with one of these:

```text
is not a valid IP address
is an IPv6 address, expected IPv4
no servers supplied; use clear_custom_dns() to switch to automatic DNS
```

**Fix:** correct the addresses. To return to automatic DNS, call `clear_custom_dns()` instead of passing an empty list.

### I used `set_ipv6_upstream()` and IPv6 DNS didn't change

**Cause:** `set_ipv6_upstream()` turns upstream IPv6 connectivity on or off. It doesn't set DNS servers.

**Fix:** set IPv6 DNS servers with [`set_custom_dns_ipv6()`](/reference/client/dns/#set_custom_dns_ipv6). IPv6 DNS works independently of the upstream setting.

## Logging

### My logs contain a session token

**Cause:** DEBUG logging from `aiohttp` isn't redacted and can include request headers that carry the session token.

**Fix:** set DEBUG only on the `eero` logger, never on the root logger. See [Logging and redaction](/guides/logging-and-redaction/).

### `Issuing write (...): its side effects have not been fully characterised against a live network.`

**Cause:** the SDK logs this WARNING once before each write whose side effects aren't fully characterized. The methods that log it have the <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> tag.

**Fix:** read the current state first, skip the write when it already matches, and never retry a failed write in a loop. After you follow this pattern, you can filter the warning out of your logs. See [Logging and redaction](/guides/logging-and-redaction/).

### `Issuing write (...): this write restarts every eero on the network, and clients lose connectivity while it does.`

**Cause:** the SDK logs this WARNING once before each DNS write and each `set_mlo_mode()` call, because they're confirmed to restart the mesh. These methods have the <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> tag.

**Fix:** read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
