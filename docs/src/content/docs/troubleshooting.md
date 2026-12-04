---
title: Troubleshooting
description: Fixes for common eero-api problems, including login and session errors, empty network lists, timeouts, rate limits, import and TypeError mistakes, writes that seem to do nothing, and DNS changes that take the network down.
---

Find the symptom below. If none matches, turn on [logging](/guides/logging-and-redaction/) for the `eero` logger and check the exception's `error_code`.

## Installation

### `ModuleNotFoundError: No module named 'eero'`

The package is installed as `eero-api` and imported as `eero`. Install it into the environment your script runs in:

```bash
pip install eero-api
```

Check with `python -c "import eero; print(eero.__version__)"`. See [Installation](/installation/).

### macOS: "operation not permitted" when activating a virtualenv

macOS quarantine attributes on the environment's files cause this. Run `xattr -cr venv` on the environment directory. See [Installation](/installation/).

### Keyring errors on a server or in a container

Headless systems often have no keyring service. Use a credential file instead: `EeroClient(use_keyring=False, cookie_file="~/.config/eero/session.json")`. See [Credential storage on headless machines](/installation/#credential-storage-on-headless-machines).

## Login and session

### Every call raises `EeroAuthenticationException`

Check these in order:

1. **Are you inside `async with`?** Stored credentials load only when the client is entered. A client used without `async with` (or a manual `__aenter__()`) has no session.
2. **Is there a stored session?** `client.is_authenticated` is `True` when a token is present. If it is `False`, log in. See [Authentication](/configuration/authentication/).
3. **Did the server reject the session?** `is_authenticated` only means a token is stored; the server decides whether it is still valid. When the server asks for a refresh, the SDK refreshes and replays the request for you. When it reports the session as expired or invalid, the call raises `EeroAuthenticationException` and `err.error_code` says why. Log in again:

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

### `login()` raises `EeroAuthenticationException` for a bad address

Every `login()` failure is raised as `EeroAuthenticationException`, including an identifier the server rejects as malformed. The server's error string is on `err.error_code`.

### I have to log in on every run

The session is not being saved anywhere durable:

- `EeroClient(use_keyring=False)` without `cookie_file` keeps the token in memory only. There is no error; it is simply gone when the process exits.
- The keyring may accept the save but not keep it. Check `client.credentials_persisted` after `verify()`: `False` means no backend kept the token.

Leave the keyring on, pass a `cookie_file`, or both. See [Session persistence](/configuration/session-persistence/).

### My account signs in with Amazon

Accounts that use Sign in with Amazon cannot log in through the SDK directly. Create a standard Eero account with an email address or phone number, invite it as an admin of your network from the Eero app, and log in with that account. See [Accounts that sign in with Amazon](/configuration/authentication/#accounts-that-sign-in-with-amazon).

## Networks

### `get_networks()` finds no networks

The response is an envelope, never a bare list, so `if not response:` never fires. Look inside `data`, whose shape varies; the [`network_list()` helper](/guides/networks/#list-your-networks) handles every shape.

If the list really is empty:

- `EeroClient.get_networks()` already falls back to the networks on the account record when `/networks` is empty, and includes networks you administer by invitation.
- `EeroAPI.networks.get_networks()` does not do either. An admin-only account sees an empty list there.
- If the account lookup itself fails, for example with a rate limit, `get_networks()` raises that exception rather than returning an empty list.

### `No network ID provided and no preferred network set`

The method you called does not auto-discover a network, and you passed no `network_id` and set no preferred network. Call `get_networks()` once first, call `client.set_preferred_network(...)`, or pass `network_id=`. See [How a network is chosen](/guides/targeting-and-caching/#how-a-network-is-chosen).

### The call acted on the wrong network

On an account with several networks, automatic selection picks the first network the API lists. Choose one explicitly with `set_preferred_network()`, or pass `network_id=` on every call. See [Accounts with several networks](/guides/targeting-and-caching/#accounts-with-several-networks).

### A setting changed to my network's ID

On `EeroClient`, `network_id` is always a trailing optional argument. Passed positionally, it binds to the first parameter instead, and the SDK does not catch the mistake for you:

```python
await client.set_upnp(network_id)                # wrong: enabled=<the ID string>
await client.set_upnp(True, network_id=network_id)   # right
```

Always pass `network_id=` by keyword. On `EeroAPI` the order is the opposite: `network_id` comes first. See [Low-level API](/guides/low-level-api/#argument-order-differs-from-eeroclient).

## Requests

### Requests time out

Each request has a 30-second overall timeout and a 10-second read timeout, and raises `EeroTimeoutException` when either is exceeded. There is no constructor option to change it. The data-usage reads accept a per-call `timeout=`. For other reads on a slow connection, retry with backoff in your own code. See [Retrying reads](/guides/error-handling/#retrying-reads).

### `EeroRateLimitException`

You exceeded the cloud's request limit. It is not published; plan for roughly 100 requests a minute. Rely on `EeroClient`'s cache instead of passing `refresh_cache=True` on every iteration, reuse one client, and fetch lists rather than single items. See [Rate limits](/guides/error-handling/#rate-limits).

### A write returned 200 but nothing changed

A 200 means the API accepted the request, not that it changed anything. The API ignores fields it does not recognise and still answers 200. Confirm every write by reading it back.

Known cases:

- `set_device_labels()` returns 200 and changes nothing. Do not rely on it.
- `pause_device()` and `set_device_nickname()` only take effect on a newer API version, which the SDK already uses. If you send these writes yourself through the [transport methods](/guides/low-level-api/#calling-an-endpoint-the-sdk-does-not-wrap), use the SDK methods instead.

## Python errors

### `ImportError: cannot import name 'EeroAuthenticationError'`

Every exception class name ends in `Exception`: `EeroAuthenticationException`, `EeroAPIException`, and so on. There are no `*Error` names. See [Exceptions](/reference/exceptions/).

### `ModuleNotFoundError: No module named 'eero.models'`

`eero.models` was removed in version 2.0.0. Every method now returns the raw JSON envelope as a dictionary.

### `AttributeError: 'dict' object has no attribute 'name'`

Responses are dictionaries. Use `response["data"]["name"]` or `.get("name")`, not attribute access.

### `TypeError: __init__() got an unexpected keyword argument`

`EeroClient` accepts `session`, `cookie_file`, `use_keyring`, `cache_timeout`, and the keyword-only `send_legacy_cookie`, `accept_language`, `user_agent` and `get_retries`. There is no `timeout`, `config_path` or `session_token` argument, and no `connect()` method. See [Client options](/configuration/client-options/).

### `except EeroAPIException` does not catch some errors

`EeroRateLimitException` and `EeroValidationException` are not subclasses of `EeroAPIException`. Add clauses for them, or catch `EeroException`. See [Error handling](/guides/error-handling/).

### Matching on `str(err)` stopped working

Exception messages never contain the response body. Branch on `err.error_code` (the API's error string, exactly as sent) or on the exception class, and read `err.envelope` for the full error body.

## DNS

### The whole network went down after a DNS change

This is expected. **A DNS write reboots every eero on the network**, a few minutes after the API accepts it, and all clients lose Wi-Fi and internet until the mesh is back. The Eero app does the same when you apply a DNS change.

- Read first, compare, and skip the write when nothing changed. Otherwise a scheduled job reboots the network on every run.
- Never retry a DNS write in a loop. Repeated writes queue repeated reboots, and the network may not settle.
- Confirm the reboot afterwards from `last_reboot` and `uptime.since_last_reboot_s` in `get_eeros(refresh_cache=True)`.

See [Network settings](/guides/network-settings/#dns).

### The servers I read back do not match what I wrote

- **IPv6 addresses are stored fully expanded.** `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`. Compare with `ipaddress.ip_address()`, never as strings.
- **Custom servers are kept when custom DNS is off.** `dns.custom.ips` still has your servers when `dns.mode` is `automatic`. Check the mode to see what is in use, and `dns.parent.ips` for the ISP resolvers.

### I cleared custom DNS and want my servers back

`clear_custom_dns()` switches the mode to automatic and keeps the stored servers. `set_dns_mode("custom")` turns them back on without retyping them.

### `EeroValidationException` from a DNS method

The SDK checks DNS input before sending: at most two servers per address family, valid addresses only, and IPv4 or IPv6 addresses for the family-specific methods. An empty list is rejected too; use `clear_custom_dns()` to go back to automatic.

### I used `set_ipv6_upstream()` and IPv6 DNS did not change

`set_ipv6_upstream()` toggles upstream IPv6 connectivity. IPv6 DNS servers are set with `set_custom_dns_ipv6()`, and they work independently of the upstream toggle.

## Logging

### My logs contain a session token

DEBUG logging from `aiohttp` is not redacted and can include request headers that carry the token. Set DEBUG only on the `eero` logger, never on the root logger. See [Logging and redaction](/guides/logging-and-redaction/).

### My logs are full of "Issuing write" warnings

They mark writes whose side effects are not fully characterised. Follow the read-compare-write pattern, then filter them out if you like. See [The write warning](/guides/logging-and-redaction/#the-write-warning).
