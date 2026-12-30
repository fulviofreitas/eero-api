---
title: Logging and redaction
description: Turn on eero-api logging without leaking the session token, understand and filter the write warning, and use get_secure_logger, redact_sensitive, and add_sensitive_pattern to keep credentials and personal data out of your own logs.
---

Turn on the SDK's logs safely, filter its write warning, and redact session tokens and personal data from your own logs.

The SDK logs through Python's standard `logging` module and installs no handlers. It prints nothing until your application configures logging. Most of its log calls go through a redacting adapter, which masks credentials and personal identifiers in logged data.

## Enable logging

All SDK loggers are under the `eero` logger and are named after their modules, such as `eero.client`, `eero.api.auth`, `eero.api.devices`, and `eero.api.dns`. Set the level on `eero`, not on the root logger:

```python title="debug_logging.py"
import asyncio
import logging

from eero import EeroClient

logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("eero").setLevel(logging.DEBUG)


async def main() -> None:
    async with EeroClient() as client:
        await client.get_eeros()


asyncio.run(main())
```

:::danger[Don't turn on DEBUG for the root logger]
`logging.basicConfig(level=logging.DEBUG)` also turns on DEBUG output from third-party libraries such as `aiohttp`. Their logs aren't redacted and can include request headers that carry your session token. Keep the root logger at `WARNING` or higher, and raise only `eero` to `DEBUG`.
:::

To narrow the output further, set levels on individual modules, such as `logging.getLogger("eero.api.auth").setLevel(logging.DEBUG)`.

## The write warning

Many write methods log one `WARNING` from their module's logger right before they send the request:

```text
Issuing write (set network name for network): its side effects have not been fully characterised against a live network. Read the current state first and skip the write when it already matches -- never retry a failed write in a loop.
```

This warning marks writes whose full effects aren't confirmed on a live network, such as whether they restart the mesh (every eero, or access point, in the network) or disconnect devices.

The DNS writes and `set_mlo_mode()` are confirmed to restart the mesh, so they log a different message:

```text
Issuing write (set MLO mode for network): this write restarts every eero on the network, and clients lose connectivity while it does. Read the current state first and skip the write when it already matches -- never retry a failed write in a loop.
```

In both messages, the text in parentheses names the operation and the kind of resource. By design, neither message includes your network ID, MAC addresses, or any other identifier. Each method's reference entry says whether the method logs a warning.

The warning is advice, not an error. After your code follows the [read-compare-write pattern](/guides/network-settings/#the-safe-write-pattern) for a call, you can filter both messages out:

```python title="quiet_write_warnings.py"
import logging


class DropWriteWarnings(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return not (
            record.levelno == logging.WARNING
            and record.name.startswith("eero.")
            and record.getMessage().startswith("Issuing write (")
        )


handler = logging.StreamHandler()
handler.addFilter(DropWriteWarnings())
logging.basicConfig(level=logging.WARNING, handlers=[handler])
```

The filter is on the handler, so it applies to records from every `eero.*` logger.

## What gets redacted

The SDK's modules log through a `SecureLoggerAdapter`. Before the adapter emits a record, it walks the log arguments, the message object, and any `extra` data. In every mapping it finds, it masks the values of keys whose names match a sensitive pattern.

Keys match case-insensitively, by substring. The default patterns cover two kinds of field:

| Kind | Example patterns | Masked as |
|---|---|---|
| Credentials | `token`, `password`, `secret`, `key`, `session`, `cookie`, `auth`, `authorization`, `bearer`, `private` | Length only: `[REDACTED:32chars]` |
| Identifiers | `login`, `email`, `phone`, `sms`, `serial`, `mac`, `ssid` | First 4 characters and length: `abcd...[REDACTED:17chars]` |

The adapter masks other value types by kind: `None` becomes `[NONE]`, a boolean becomes `[REDACTED:bool]`, a number becomes `[REDACTED:number]`, and an empty string becomes `[EMPTY]`. A container nested more than 16 levels deep, or part of a reference cycle, becomes `[REDACTED:cyclic-or-too-deep]`.

The full default set is `eero.logging.DEFAULT_SENSITIVE_PATTERNS`. For the complete list, see [Secure logging](/reference/utilities/#secure-logging).

:::caution[What redaction doesn't cover]
- **Plain strings aren't inspected.** The adapter masks only values under a matching key in a mapping. A session token passed directly as a format argument, as in `log.debug("token=%s", token)`, is logged unchanged.
- **Not every SDK logger redacts.** `eero.client`, `eero.api.ac_compat`, `eero.api.burst_reporters`, `eero.api.dns`, `eero.api.security`, `eero.api.support`, and `eero.api.transfer` use plain standard-library loggers.
- **Third-party loggers,** such as `aiohttp`, aren't redacted at all.
- **Substring matching can over-match.** For example, the adapter masks a key such as `keyboard` because it contains `key`.

Treat redaction as a safety net, and keep DEBUG logs out of shared or long-term storage.
:::

## Redact your own logs

The top-level package exports two redaction helpers.

[`redact_sensitive(value)`](/reference/utilities/#redact_sensitive) returns a redacted copy of a dict, list, or tuple at any nesting depth. It never changes its argument. Use it before you log or store an API response:

```python title="redact_response.py"
import asyncio
import json

from eero import EeroClient, redact_sensitive


async def main() -> None:
    async with EeroClient() as client:
        devices = await client.get_devices()
        safe = redact_sensitive(devices)
        print(json.dumps(safe, indent=2)[:2000])  # MAC addresses and similar fields are masked


asyncio.run(main())
```

[`get_secure_logger(name)`](/reference/utilities/#get_secure_logger) returns a `SecureLoggerAdapter`. Use it in place of `logging.getLogger(name)` to redact automatically:

```python title="secure_logger.py"
import logging

from eero import get_secure_logger

logging.basicConfig(level=logging.INFO, format="%(message)s")

log = get_secure_logger(__name__)
log.info("Saved session: %s", {"user_token": "YOUR-SESSION-TOKEN", "status": "ok"})
# Saved session: {'user_token': '[REDACTED:18chars]', 'status': 'ok'}
```

### Add your own patterns

[`add_sensitive_pattern(pattern)`](/reference/utilities/#add_sensitive_pattern) returns a **new** frozenset that contains the default patterns plus yours. It doesn't change the defaults or any existing logger. Pass the result to `get_secure_logger()` or `redact_sensitive()`:

```python title="custom_patterns.py"
from eero import get_secure_logger, redact_sensitive
from eero.logging import add_sensitive_pattern

patterns = add_sensitive_pattern("nickname")

log = get_secure_logger("myapp.eero", sensitive_patterns=patterns)
safe = redact_sensitive({"nickname": "Living room TV"}, patterns=patterns)
print(safe)
```

Import `add_sensitive_pattern` from `eero.logging`; the top-level package doesn't export it. The SDK treats a pattern that you add as an identifier, so its values keep their first 4 characters. To show lengths only, pass `visible_chars=0` to `get_secure_logger()` or `redact_sensitive()`.

## Share logs safely in a bug report

Before you paste logs or responses into a GitHub issue, follow these steps:

1. Check that you didn't set the root logger to `DEBUG`. If you did, run the program again with only `logging.getLogger("eero").setLevel(logging.DEBUG)`, and use the new output.
2. Search the log for `X-User-Token`, `Cookie`, `Set-Cookie`, `s=`, `session_id`, and `user_token`, and delete every token value that you find. The SDK redacts only the records that its secure loggers write.
3. Delete your email address and phone number from `aiohttp` output and from the SDK modules that use plain loggers. The secure loggers mask these values only when they appear under a matching key in a mapping.
4. Delete the Wi-Fi password and the guest network password from any network response that you include.
5. Shorten or leave out full response bodies. MAC addresses, hostnames, and device nicknames can identify people and devices. If you include a response, pass it through `redact_sensitive()` first, and then check the fields that the default patterns don't cover, such as `hostname` and `nickname`.
6. Check any `extra` data that you added to your own log calls.

## Related

- [Secure logging reference](/reference/utilities/#secure-logging): full signatures and every default pattern.
- [Authentication](/configuration/authentication/): how the SDK handles the session token.
- [Troubleshooting](/troubleshooting/#logging): fixes for logging problems.
