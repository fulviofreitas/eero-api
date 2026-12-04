---
title: Logging and redaction
description: Turn on eero-api's logging safely, understand the write warning it emits, and use its secure logger and redact_sensitive helper to keep session tokens and personal data out of your own logs.
---

The SDK logs through Python's standard `logging` module and installs no handlers of its own. Nothing is printed until your application configures logging. Most of its log calls go through a redacting adapter, so credentials and personal identifiers in logged data are masked.

## Enable logging

All SDK loggers sit under the `eero` logger, named after their modules: `eero.client`, `eero.api.auth`, `eero.api.devices`, `eero.api.dns`, and so on. Set the level on `eero`, not on the root logger:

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

:::danger[Do not turn on DEBUG for the root logger]
`logging.basicConfig(level=logging.DEBUG)` also enables DEBUG output from third-party libraries such as `aiohttp`. Their logs are not redacted and can include request headers that carry your session token. Keep the root logger at `WARNING` or higher, and raise only `eero` to `DEBUG`.
:::

To narrow the output further, set levels on individual modules, such as `logging.getLogger("eero.api.auth").setLevel(logging.DEBUG)`.

## The write warning

Many write methods log one `WARNING` from their module's logger just before sending the request:

```text
Issuing write (set network name for network): its side effects have not been fully characterised against a live network. Read the current state first and skip the write when it already matches -- never retry a failed write in a loop.
```

It marks writes whose full effects, such as whether they restart the mesh or disconnect clients, have not been confirmed on a live network. The text in parentheses names the operation and the kind of resource. By design it does not include your network ID, MAC address or any other identifier. Each method's reference entry says whether it logs this warning.

The warning is intentional advice, not an error. Once your code follows the read-compare-write pattern for that call, you may filter it out:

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

The SDK's modules log through a `SecureLoggerAdapter`. Before a record is emitted, the adapter walks the log arguments, the message object and any `extra` data. In every mapping it finds, it masks the values of keys whose names match a sensitive pattern.

Keys are matched case-insensitively, by substring. The default patterns cover two kinds of field:

| Kind | Example patterns | Masked as |
|---|---|---|
| Credentials | `token`, `password`, `secret`, `key`, `session`, `cookie`, `auth`, `authorization`, `bearer`, `private` | Length only: `[REDACTED:32chars]` |
| Identifiers | `login`, `email`, `phone`, `sms`, `serial`, `mac`, `ssid` | First 4 characters and length: `abcd...[REDACTED:17chars]` |

Other value types are masked by kind: `None` becomes `[NONE]`, a boolean `[REDACTED:bool]`, a number `[REDACTED:number]`, and an empty string `[EMPTY]`. A container nested more than 16 levels deep, or part of a reference cycle, is replaced by `[REDACTED:cyclic-or-too-deep]`.

The full default set is `eero.logging.DEFAULT_SENSITIVE_PATTERNS`.

:::caution[What redaction does not cover]
- **Plain strings are not inspected.** Only values under a matching key in a mapping are masked. A token passed directly as a format argument, as in `log.debug("token=%s", token)`, is logged as is.
- **Not every SDK logger redacts.** `eero.client`, `eero.api.ac_compat`, `eero.api.burst_reporters`, `eero.api.dns`, `eero.api.security`, `eero.api.support` and `eero.api.transfer` use plain standard-library loggers.
- **Third-party loggers** such as `aiohttp` are not redacted at all.
- Substring matching can over-match: a key such as `keyboard` is masked because it contains `key`.

Treat redaction as a safety net, and keep DEBUG logs out of shared or long-lived storage.
:::

## Redact your own logs

Two helpers are exported from the top-level package.

[`redact_sensitive(value)`](/reference/utilities/#redact_sensitive) returns a redacted copy of a dict, list or tuple, at any nesting depth. It never changes its argument. Use it before logging or storing an API response:

```python title="redact_response.py"
import asyncio
import json

from eero import EeroClient, redact_sensitive


async def main() -> None:
    async with EeroClient() as client:
        devices = await client.get_devices()
        safe = redact_sensitive(devices)
        print(json.dumps(safe, indent=2)[:2000])   # MAC addresses and similar fields are masked


asyncio.run(main())
```

[`get_secure_logger(name)`](/reference/utilities/#get_secure_logger) returns a `SecureLoggerAdapter`, a drop-in replacement for `logging.getLogger(name)` that redacts automatically:

```python
from eero import get_secure_logger

log = get_secure_logger(__name__)
log.info("Saved session: %s", {"user_token": "YOUR-SESSION-TOKEN", "status": "ok"})
# Saved session: {'user_token': '[REDACTED:18chars]', 'status': 'ok'}
```

### Add your own patterns

[`add_sensitive_pattern(pattern)`](/reference/utilities/#add_sensitive_pattern) returns a **new** frozenset: the default patterns plus yours. It does not change the defaults or any existing logger. Pass the result to `get_secure_logger()` or `redact_sensitive()`:

```python
from eero import get_secure_logger, redact_sensitive
from eero.logging import add_sensitive_pattern

patterns = add_sensitive_pattern("nickname")

log = get_secure_logger("myapp.eero", sensitive_patterns=patterns)
safe = redact_sensitive({"nickname": "Living room TV"}, patterns=patterns)
```

`add_sensitive_pattern` is imported from `eero.logging`; it is not exported from the top-level package. A pattern you add is treated as an identifier, so its values keep their first 4 characters. Pass `visible_chars=0` to `get_secure_logger()` or `redact_sensitive()` to show lengths only.

See the [secure logging reference](/reference/utilities/#secure-logging) for the full signatures.
