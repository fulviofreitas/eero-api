# 🔧 Troubleshooting

Common issues and their solutions when using the Eero API Python client.

---

## macOS: "operation not permitted" when activating venv

If you see this error when trying to activate the virtual environment:

```
(eval):source:1: operation not permitted: venv/bin/activate
```

This is caused by macOS quarantine attributes on downloaded files. Fix it by running:

```bash
xattr -cr venv
```

> 💡 **Tip:** If using `uv`, you won't encounter this issue as `uv` manages its own environment.

---

## Authentication Issues

### Amazon Login Accounts

If your Eero account uses Amazon for login (Sign in with Amazon), this library may not work directly due to API limitations.

**Workaround:**

1. Have someone in your household create a standard Eero account with an email address or phone number (not Sign in with Amazon)
2. In the Eero app, invite that account as an admin to your network
3. Use those new credentials to authenticate with this library

```python
async with EeroClient() as client:
    # Use the new email/phone account, not your Amazon-linked account
    await client.login("new-admin@example.com")
    code = input("Enter verification code: ")
    await client.verify(code)
```

> **Note**: The invited admin account will have full access to manage the network.

---

### Session Rejected by the Server

There is no client-side session expiry: `is_authenticated` only means a token is stored, and the server decides whether it is still valid. When the server asks for a refresh (`error.session.refresh`) the SDK refreshes and replays the request for you. When it reports the session as expired, invalid, or revoked, the call raises `EeroAuthenticationException` and `err.error_code` tells you which. Clear the stored token and re-authenticate:

```python
from eero import EeroClient
from eero.exceptions import EeroAuthenticationException

async with EeroClient() as client:
    try:
        await client.get_networks()
    except EeroAuthenticationException as err:
        print(f"Session rejected: {err.error_code}")
        await client.clear_session_token()
        await client.login("you@example.com")
        code = input("Enter verification code: ")
        await client.verify(code)
```

> **Note**: A token that the server rejects during a refresh is already cleared from storage by the SDK — credentials are kept only for the verification group (`error.verification.*`, `error.login.*`, `error.too.many.resends`, `error.email.unverified`, meaning the OTP flow was never completed — call `verify()`) or `error.session.refresh`. The `clear_session_token()` above is harmless in that case.

> 💡 **Tip:** `EeroClient` also exposes `login()`/`verify()`/`resend_verification_code()`/`logout()`/`clear_auth_data()` directly (`resend_verification_code()` and `clear_auth_data()` since 8.4.0) — use these public methods instead of reaching into `client._api` for auth. `client._api.<domain>` is private (not covered by semver) but it IS the documented escape hatch for domain methods that have no `EeroClient` wrapper — see [API Reference](API-Reference).

### Check Authentication Status

```python
async with EeroClient() as client:
    if client.is_authenticated:
        print("Authenticated")
    else:
        print("Not authenticated - need to login")
```

---

## Network Connection Issues

### No Networks Found

`get_networks()` returns a raw envelope, never a bare list — so `if not networks:` on the response itself will never fire. Check the `data` payload instead:

```python
async with EeroClient() as client:
    response = await client.get_networks()
    data = response.get("data") or {}
    networks = data if isinstance(data, list) else (data.get("networks") or data.get("data") or [])
    if not networks:
        print("No networks found - check your Eero account")
```

> **Note**: For a reusable shape-tolerant helper, see [Raw Response Format](Raw-Response-Format#the-networks-shape-specifically).

> **Note**: If the `/networks` endpoint returns empty, `EeroClient.get_networks()` automatically falls back to extracting networks from the `/account` endpoint (see `src/eero/client.py`). If you're still seeing an empty list after that fallback, verify the account actually has networks associated with it. If the `/account` read itself fails (for example `EeroAuthenticationException` or `EeroRateLimitException`), `get_networks()` raises that exception instead of returning an empty list, and the failure is not cached, so the next call retries.

### API Timeouts

Every request defaults to `aiohttp.ClientTimeout(total=30, sock_read=10)` (see `src/eero/api/base.py`). There is no `timeout` constructor argument on `EeroClient`, `EeroAPI` or `BaseAPI`. It can be replaced per call with a `timeout=` kwarg on the `BaseAPI` transport methods, and the nine time-windowed data-usage reads on `EeroClient` (`get_data_usage` and the other `get_*data_usage*` methods, not `get_data_usage_report_settings`) take a keyword-only `timeout`; other `EeroClient` methods do not expose it.

If you're on a slow or unreliable connection, retry with backoff in your own code and catch `EeroTimeoutException`:

```python
import asyncio
from eero import EeroClient
from eero.exceptions import EeroTimeoutException

async def get_networks_with_retry(client: EeroClient, attempts: int = 3):
    for attempt in range(attempts):
        try:
            return await client.get_networks()
        except EeroTimeoutException:
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(2 ** attempt)
```

---

## Import Errors

### `ModuleNotFoundError: No module named 'eero'`

```bash
# Install the package
pip install eero-api

# Or install from source
pip install -e .
```

### `ImportError: cannot import name 'EeroAuthenticationError'`

Exception names all end in `Exception`, not `Error` — there is no `EeroAuthenticationError`, only `EeroAuthenticationException`. These classes have never been named `*Error` in any release, so this is a typo rather than a rename to chase; earlier versions of this wiki documented the wrong names. See [Error Handling](Error-Handling) for the full hierarchy.

### My `except EeroAPIException` block stopped catching 404s / 403s / 400s

It still catches 404s and `error.access.denied` 403s — since v8.0.0 those raise `EeroNotFoundException` and `EeroAccessDeniedException`, both **subclasses** of `EeroAPIException`. What it no longer catches is an API `400` carrying a form-error string (`error.form.errors`, `error.form.email.malformed`, …): that now raises `EeroValidationException`, which derives from `EeroException` only. Add an `except EeroValidationException` clause (or catch `EeroException`). The one exception is `login()`: a server-rejected identifier (400, `error.form.*`) is re-wrapped there and surfaces as `EeroAuthenticationException`, with the `error.form.*` string on `error_code`. See [Error Handling](Error-Handling#the-error-catalogue-eeroerrors).

### My code matched on `str(exc)` and no longer works

Exception messages no longer contain the response body. The message is the recognised `meta.error` catalogue string (trimmed, lowercased) or the fixed label `unrecognised error string`; `EeroAPIException` and its subclasses prefix it with `API error <status>: `, while `EeroAuthenticationException` (all 401s), `EeroRateLimitException` and API-reported `EeroValidationException` carry no status in the message at all. `meta.code`, the raw body and the URL are never embedded. Match on `exc.error_code` (the exact `meta.error` string) or on the exception class instead, and read `exc.envelope` for the API's full error metadata. See [Migration](Migration#error-classes-and-attributes).

### `ModuleNotFoundError: No module named 'eero.models'`

`eero.models` was removed in v2.0.0. Every API method now returns a raw `Dict[str, Any]` envelope instead of Pydantic models. See [Migration](Migration) and [Raw Response Format](Raw-Response-Format).

### `AttributeError: 'dict' object has no attribute 'name'`

You're using attribute access (`network.name`) on a v2.0+ raw response. Use dict access instead (`network["name"]` or `response["data"]["name"]`). See [Raw Response Format](Raw-Response-Format).

### `TypeError: __init__() got an unexpected keyword argument '...'`

`EeroClient.__init__` only accepts `session`, `cookie_file`, `use_keyring`, `cache_timeout`, and the keyword-only `send_legacy_cookie`, `accept_language`, and `get_retries`. There is no `timeout`, `config_path`, or `session_token` constructor argument, and no `connect()` method — use the async context manager (`async with EeroClient() as client:`) for lifecycle management, or call `await client.close()` when you do not. See [Configuration](Configuration#-constructor-reference).

### `TypeError` from `get_data_usage(...)` after upgrading

The v8.0.0 signature is `get_data_usage(network_id, *, start, end, cadence, timezone=None)` — the old `payload` dict and free-form `resource` argument are gone, and the API requires `start`, `end`, and `cadence` (`"daily"` or `"hourly"`) as query parameters. See [Migration](Migration#v7x--v800).

### `get_ouicheck` raises `EeroNotFoundException`

The API responds `404` (raised as `EeroNotFoundException` since v8.0.0) to `GET /networks/{id}/ouicheck` unless both `serial` and `version` query parameters are present. Since v8.0.0 they are required keyword-only arguments — `get_ouicheck(network_id, *, serial=..., version=...)` — taken from the eero envelope returned by `get_eeros()`.

---

## Configuration Issues

### Credentials Not Persisting Across Runs

If you construct `EeroClient(use_keyring=False)` without also passing `cookie_file`, credentials silently fall back to in-memory storage and are lost the moment the process exits — there's no error, just a re-login prompt on the next run. Either leave `use_keyring=True` (the default) or pass an explicit `cookie_file` path. See [Credential Storage](Credential-Storage).

### Passing `network_id` as the First Positional Argument

On `EeroClient`, `network_id` is always a **trailing optional keyword argument**, never the first positional. Passing it positionally silently binds it to the wrong parameter instead of raising an error:

```python
# Wrong: network_id lands in the `enabled` parameter
await client.set_upnp(network_id)  # sets enabled=<truthy string>, ignores network_id

# Right
await client.set_upnp(True, network_id=network_id)
```

See [Network Targeting](Network-Targeting) for the full calling convention.

### `EeroRateLimitException` / HTTP 429

The Eero Cloud API allows roughly 100 requests/minute. If you're polling frequently, rely on `EeroClient`'s built-in TTL cache (`cache_timeout`, default 60s) instead of calling with `refresh_cache=True` on every iteration. See [Caching and Rate Limits](Caching-and-Rate-Limits).

### Device or Network Writes Appear to Succeed but Have No Effect

Some write endpoints return `200 OK` but don't persist the change server-side. This is a known upstream quirk of the Eero Cloud API's `/2.2` endpoint for two device writes — `set_device_nickname` and `pause_device` — where `/2.3` is required and is what this SDK already uses for those calls (see `src/eero/const.py`, issue #102). `block_device` is unaffected — it writes via `/2.2` `POST`/`DELETE /networks/{id}/blacklist` (issue #109). If you're seeing this on a custom request path, double-check you're not bypassing the SDK's endpoint selection.

### `set_device_priority` is gone

`set_device_priority` was removed in v8.0.0 — the API never exposed device-level priority; the method returned `200 OK` and changed nothing (issue #111). Use [SQM](Deprecations) (`set_sqm`, a single on/off toggle) instead. See [Deprecations](Deprecations).

---

## DNS Issues

### My whole network went down after changing DNS

Expected. **A DNS change reboots every eero on the network.** Wi-Fi and internet drop for all clients until the mesh comes back.

Verified on 2026-09-12: two DNS writes were followed ~5 minutes later by all four nodes rebooting within a 17-second window. The eero app does the same thing when you apply a DNS change.

Two practical consequences:

- **Don't write unless something actually changed.** Read first, compare, skip the write if it already matches. Otherwise a scheduled job reboots the network on every run.

  ```python
  data = (await client.get_dns_settings())["data"]
  current = data["dns"]["custom"]["ips"]
  if sorted(current) != sorted(wanted):
      await client.set_custom_dns(wanted)
  ```

- **Don't retry in a loop.** A burst of writes appears to queue a burst of reboots. A probe session that issued ~10 writes in a few minutes left a network unreachable until it was reset from the app — the repeated reboots never let it converge.

The API returns `200` immediately and the reboot follows minutes later, so a successful call is not an all-clear. You can confirm afterwards by reading `last_reboot` / `uptime.since_last_reboot_s` from `get_eeros()`.

### I set custom DNS and nothing changed

**On eero-api < 7.0.0 this is expected — the DNS write methods did nothing.** `set_custom_dns`, `set_dns_mode` and `clear_custom_dns` sent a `custom_dns` field; `set_dns_caching` sent a separate `dns_caching` field. Neither field exists in the API, and the backend accepts unrecognised keys with `200 OK` and discards them (issue #123). Upgrade to v7.0.0 or later.

On v7.0.0+, verify the write landed by reading it back — `get_dns_settings` is never cached, so a read immediately after a write is always fresh:

```python
await client.set_custom_dns(["9.9.9.9"])
data = (await client.get_dns_settings())["data"]
print(data["dns"]["mode"], data["dns"]["custom"]["ips"])
```

### `set_ipv6_dns` is gone

`set_ipv6_dns` was removed in v8.0.0. It never set DNS servers — it toggled `ipv6_upstream`, the network-level IPv6 connectivity setting, and the name was misleading (issue #125). Use `set_ipv6()` for the connectivity toggle, or `set_custom_dns_ipv6()` for IPv6 DNS servers.

IPv6 DNS works independently of `ipv6_upstream`: the IPv6 servers can be configured and active while `ipv6_upstream` is `false`.

### The servers I read back don't match what I wrote

Two likely causes:

- **IPv6 is stored fully expanded.** `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`. Compare via `ipaddress.IPv6Address(a) == ipaddress.IPv6Address(b)`, never string equality.
- **You're reading `dns.custom.ips` while the mode is `automatic`.** Those two are independent: the API retains your servers when custom DNS is switched off. Check `dns.mode` to know what is actually in use, and `dns.parent.ips` for the ISP resolvers being used instead.

### I cleared custom DNS and my servers are gone from the app

They aren't — they're retained, and the app shows them again once custom DNS is switched back on. `clear_custom_dns` flips `dns.mode` to `automatic`; it never sends an empty server list, so `dns.custom.ips` keeps its contents.

To switch back on without retyping anything:

```python
await client.set_dns_mode("custom")   # re-enables the stored servers
```

Both behaviours were live-verified on 2026-09-12 against API 2.2.

### `EeroValidationException` on a DNS call that used to work

Expected on v7.0.0+. Over-limit input (more than 2 servers per address family) used to be silently truncated and now raises. Malformed literals and family mismatches are also rejected locally now. See [Migration](Migration#v6x--v700).

---

## Debug Mode

For detailed logging when troubleshooting issues, enable Python's standard logging — but be aware of what that exposes.

```python
import logging
from eero.logging import get_secure_logger

logging.basicConfig(level=logging.WARNING)
logging.getLogger("eero").setLevel(logging.DEBUG)
logging.getLogger("aiohttp").setLevel(logging.WARNING)

_LOGGER = get_secure_logger(__name__)
_LOGGER.debug("Response: %s", {"user_token": "secret123", "status": "ok"})
# Output: Response: {'user_token': '[REDACTED:9chars]', 'status': 'ok'}
```

> ⚠️ **Warning:** Most of this SDK's own logging (the transport, auth, storage and the majority of domain APIs) goes through `SecureLoggerAdapter`, which automatically redacts sensitive fields (tokens, cookies, passwords — see `src/eero/logging.py`). But calling `logging.basicConfig(level=logging.DEBUG)` also turns on DEBUG logging for third-party libraries like `aiohttp`, which are **not** redacted and can print the raw `X-User-Token` and `Cookie` request headers — your live session token — to your logs. Scope DEBUG level to your own loggers in production rather than the root logger. See [Logging and Security](Logging-and-Security) for details.

---

## 🔗 Related Pages

- [Python API](Python-API) — API documentation
- [Configuration](Configuration) — Setup options
- [Authentication](Authentication) — Login and session lifecycle
- [Credential Storage](Credential-Storage) — Keyring, file, and memory backends
- [Raw Response Format](Raw-Response-Format) — The envelope shape and why attribute access fails
- [Network Targeting](Network-Targeting) — Correct `network_id` calling convention
- [Caching and Rate Limits](Caching-and-Rate-Limits) — Avoiding `EeroRateLimitException`
- [Migration](Migration) — Upgrading from pre-v2.0 releases
- [Deprecations](Deprecations) — No-op and removed surface
- [Logging and Security](Logging-and-Security) — Safe debug logging
