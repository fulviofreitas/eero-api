---
title: Introduction
description: What eero-api is, who it is for, the design decisions behind it, its two entry points (EeroClient and EeroAPI), the projects built on it, and the Python versions it supports.
---

eero-api is an async Python SDK for the Eero cloud API, the service the Eero mobile app uses to manage a mesh Wi-Fi network. With it you can read your networks, eero nodes, connected devices and profiles, and change settings such as DNS, the guest network or a profile's scheduled pauses.

It is published on PyPI as [`eero-api`](https://pypi.org/project/eero-api/) and imported as `eero`. This documentation covers version **8.5.3**.

## Who it is for

- **Home-automation and monitoring builders** who want network state in a dashboard, an exporter or a home-automation hub.
- **SREs and network administrators** who want to script routine changes, such as rotating a guest password or pausing a profile on a schedule.
- **Tool authors** who need a dependable transport layer and prefer to shape the data themselves.

If you want a ready-made tool rather than a library, look at the [ecosystem](#ecosystem) first.

## Design

### Async only

Every network operation is a coroutine. There is no synchronous API, and neither client supports a plain `with` block. You drive the SDK from an event loop: `asyncio.run()` in a script, top-level `await` in a notebook, or your framework's own loop. [Quick start](/getting-started/quick-start/) shows both.

### Raw JSON responses

Methods return the API's response body unchanged, as a `Dict[str, Any]`:

```python
{"meta": {"code": 200, ...}, "data": ...}
```

`data` may be an object or a list, depending on the endpoint. The SDK does not rename fields, normalise values or wrap the result in model classes. This keeps the SDK honest about what the cloud actually returned, and means a new field appears in your code the day the API starts sending it. The cost is that you extract fields yourself. Read them with `.get()`, because the API is undocumented and fields can be missing.

### Secure credential storage

You log in with a one-time code sent to your email address or phone. The resulting session token is saved to the OS keyring by default. You can choose a `0600` JSON file instead, or keep the token in memory only. See [Session persistence](/configuration/session-persistence/).

Most of the SDK's own loggers redact tokens, passwords, emails, phone numbers, serial numbers and MAC addresses. See [Logging and redaction](/guides/logging-and-redaction/).

### A read cache

`EeroClient` keeps an in-memory cache of account, network, eero, device and profile reads, valid for 60 seconds by default. Repeated reads in a script or a polling loop do not hit the API every time. Writes drop the cache entries they affect. See [Network targeting and caching](/guides/targeting-and-caching/).

### Careful writes

Some settings writes restart every eero on the network. A DNS change, for example, takes the whole mesh offline for a few minutes. The SDK documents which writes are known to do this, logs a warning before writes whose side effects are not fully characterised, and never retries a write on its own. The guides show the read, compare, then write pattern to use. See [Network settings](/guides/network-settings/).

## Two entry points

| | `EeroClient` | `EeroAPI` |
|---|---|---|
| Import | `from eero import EeroClient` | `from eero import EeroAPI` |
| Shape | One flat object with more than 200 methods | 38 domain objects, such as `api.networks` and `api.dns` |
| `network_id` | Optional: falls back to a preferred network | Required on every network-scoped call |
| Cache | Yes, 60 s by default | No |
| Recommended for | Almost everything | Explicit control, link-following with `parent=`, the transport escape hatch |

Start with `EeroClient`. Reach for `EeroAPI` when you need something the client does not offer. [Low-level EeroAPI](/guides/low-level-api/) explains when that is.

```python
import asyncio

from eero import EeroAPI, EeroClient


async def main() -> None:
    async with EeroClient() as client:
        devices = await client.get_devices()          # network resolved for you

    async with EeroAPI() as api:
        networks = await api.networks.get_networks()  # no cache, no defaults


asyncio.run(main())
```

## Ecosystem

These projects are built on eero-api:

| Project | What it is |
|---|---|
| [eeroctl](https://github.com/fulviofreitas/eeroctl) | Terminal interface for Eero networks |
| [eero-ui](https://github.com/fulviofreitas/eero-ui) | Svelte dashboard for network management |
| [eero-prometheus-exporter](https://github.com/fulviofreitas/eero-prometheus-exporter) | Prometheus metrics for monitoring |
| [home-assistant-eero](https://github.com/fulviofreitas/home-assistant-eero) | Home Assistant integration (HACS) for eero networks, eeros, profiles and devices |
| [rusteero](https://github.com/fulviofreitas/rusteero) | Async Rust port of this library |

## Supported Python versions

eero-api requires Python 3.12 or later. The package declares support for Python 3.12, 3.13 and 3.14. Its runtime dependencies are `aiohttp`, `keyring` and `pydantic`. See [Installation](/installation/).

## Disclaimers

:::caution[Unofficial project]
eero-api is not affiliated with or endorsed by Eero. The cloud API is undocumented and can change without notice. Pin the version you depend on, for example `eero-api==8.5.3`, and read the [changelog](https://github.com/fulviofreitas/eero-api/blob/master/CHANGELOG.md) before upgrading across a major version.
:::

:::note[Amazon sign-in accounts]
If your Eero account signs in with Amazon, the email or phone one-time-code login may not work for it. The workaround is to have someone create a standard Eero account and invite it as an admin to your network. See [Authentication](/configuration/authentication/#accounts-that-sign-in-with-amazon).
:::
