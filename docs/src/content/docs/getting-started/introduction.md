---
title: Introduction
description: eero-api is an unofficial async Python 3.12+ SDK that reads and changes Eero mesh Wi-Fi networks through the Eero cloud API, returning the API's raw JSON.
---

Use eero-api to read and change your Eero Wi-Fi network from Python. You can list your networks, eeros, connected devices, and profiles, and change settings such as DNS, the guest network, and a profile's scheduled pauses.

An Eero network is a _mesh_: several Wi-Fi access points that work together as one network. Each access point is an _eero_. eero-api talks to the Eero cloud API, the same service that the Eero mobile app uses.

- **Package name on PyPI:** [`eero-api`](https://pypi.org/project/eero-api/)
- **Import name:** `eero`
- **Version these docs describe:** 8.5.3
- **Python:** 3.12 or later

## Who uses eero-api

- **Home-automation and monitoring developers** who want network state in a dashboard, an exporter, or a home-automation hub.
- **SREs and network administrators** who script routine changes, such as rotating a guest password or pausing a profile on a schedule.
- **Tool authors** who need a dependable transport layer and want to shape the data themselves.

If you want a ready-made tool instead of a library, see [Projects built on eero-api](#projects-built-on-eero-api).

## How eero-api behaves

### Every network operation is async

Every network operation is a coroutine. There is no synchronous API, and neither client supports a plain `with` block. Run the SDK from an event loop: `asyncio.run()` in a script, top-level `await` in a notebook, or your framework's own loop. The [quick start](/getting-started/quick-start/) shows each case.

### Methods return the raw JSON response

Every method returns the API's response body unchanged, as a `Dict[str, Any]`:

```python
{"meta": {...}, "data": ...}
```

Depending on the endpoint, `data` is an object or a list. The SDK doesn't rename fields, convert values, or wrap results in model classes. You see exactly what the cloud returned, and a new field reaches your code as soon as the API sends it. In return, you extract fields yourself. Read them with `.get()`, because the API is undocumented and any field can be missing. For details, see [Raw response format](/reference/raw-responses/).

### Credentials are stored securely

You log in with a _verification code_, a one-time password (OTP) that Eero sends to your email address or phone. The SDK exchanges the code for a _session token_ and saves the token in the OS keyring by default. You can choose a JSON file with mode `0600` instead, or keep the token in memory only. For details, see [Session persistence](/configuration/session-persistence/).

Most of the SDK's loggers redact session tokens, passwords, email addresses, phone numbers, serial numbers, and MAC addresses. For details, see [Logging and redaction](/guides/logging-and-redaction/).

### Reads are cached for 60 seconds

`EeroClient` caches account, network, eero, device, and profile reads in memory for 60 seconds by default. Repeated reads in a script or polling loop don't call the API every time. A write drops the cache entries that it affects. For details, see [Network targeting and caching](/guides/targeting-and-caching/).

### Writes are never retried

Some settings writes restart every eero on the network. A DNS change, for example, takes the whole mesh offline for several minutes. The SDK documents which writes are known to do this, logs a warning before most of them and before writes whose side effects aren't fully characterized, and never retries a write by itself. To change settings safely, read the current value, compare it with the value you want, and write only when they differ. For the full pattern, see [Network settings](/guides/network-settings/).

## Choose an entry point

eero-api has two clients. Start with `EeroClient`. Use `EeroAPI` only when you need something that `EeroClient` doesn't offer; [Low-level API](/guides/low-level-api/) describes those cases.

| | `EeroClient` | `EeroAPI` |
|---|---|---|
| Import | `from eero import EeroClient` | `from eero import EeroAPI` |
| Shape | One flat object with more than 200 methods | 38 domain objects, such as `api.networks` and `api.dns` |
| `network_id` | Optional: falls back to a preferred network | Required on every network-scoped call |
| Cache | Yes, 60 seconds by default | No |
| Use it for | Almost everything | Explicit control, following links with `parent=`, and raw transport calls |

The following program uses both clients:

```python title="entry_points.py"
import asyncio

from eero import EeroAPI, EeroClient


async def main() -> None:
    async with EeroClient() as client:
        devices = await client.get_devices()          # the client picks the network
        print(devices["meta"])

    async with EeroAPI() as api:
        networks = await api.networks.get_networks()  # no cache, no defaults
        print(networks["meta"])


asyncio.run(main())
```

Both clients need a saved session token. To log in for the first time, follow the [quick start](/getting-started/quick-start/).

## Projects built on eero-api

- [eeroctl](https://github.com/fulviofreitas/eeroctl): a command-line interface for Eero networks.
- [eero-ui](https://github.com/fulviofreitas/eero-ui): a Svelte dashboard for network management.
- [eero-prometheus-exporter](https://github.com/fulviofreitas/eero-prometheus-exporter): Prometheus metrics for monitoring.
- [home-assistant-eero](https://github.com/fulviofreitas/home-assistant-eero): a Home Assistant integration, installed through HACS, for networks, eeros, profiles, and devices.
- [rusteero](https://github.com/fulviofreitas/rusteero): an async Rust port of this library.

### Projects that use eero-api

These community projects depend on eero-api:

- [eero-dashboard](https://github.com/xrvk/eero-dashboard): a self-hosted React and FastAPI dashboard for Eero mesh networks.
- [eero-cli](https://github.com/lidless-labs/eero-cli) by lidless-labs: a small CLI for non-interactive SMS login, device listing, and bulk device blocking.
- [py-bandwith-monitor](https://github.com/awongCM/py-bandwith-monitor): a Python bandwidth monitor with an optional Eero data source.
- [assorted](https://github.com/jss367/assorted/tree/master/network_debug/check_eero_routers): personal scripts that debug and inspect Eero routers.
- [tripwire](https://github.com/mwhagedorn/tripwire): detects new, missing, renamed, or regrouped devices against a saved baseline, with a CLI and an MCP server.

To list your project, open a pull request in the [eero-api repository](https://github.com/fulviofreitas/eero-api) that adds it to the README.

### Build your own integration

Projects built on eero-api tend to follow these practices:

- **Own your schema.** Responses are raw, and the API is undocumented. Define your own types at your application's boundary, so that a renamed field breaks your code in one place. For an example, see [Add types in your own code](/reference/raw-responses/#add-types-in-your-own-code).
- **Stay under the rate limit.** Plan for about 100 requests a minute per account. Raise `cache_timeout` instead of adding sleeps. For details, see [Rate limits](/guides/targeting-and-caching/#rate-limits).
- **Store your own settings.** The SDK persists only the session token. Your project owns everything else, such as which network to use.
- **Pin the version.** Major releases contain breaking changes. Before you upgrade, read the [Migration guide](/project/migration/).

## Supported Python versions

eero-api requires Python 3.12 or later. The package declares support for Python 3.12, 3.13, and 3.14. Its runtime dependencies are `aiohttp`, `keyring`, and `pydantic`. For install options, see [Installation](/installation/).

## Limitations

:::caution[Unofficial project]
eero-api isn't affiliated with or endorsed by Eero. The cloud API is undocumented and can change without notice. Pin the version you depend on, for example `eero-api==8.5.3`, and read the [changelog](https://github.com/fulviofreitas/eero-api/blob/master/CHANGELOG.md) before you upgrade to a new major version.
:::

If your Eero account signs in with Amazon, the email or phone login might not work for it. As a workaround, invite a standard Eero account as an admin of your network and log in with that account. For the steps, see [Accounts that sign in with Amazon](/configuration/authentication/#accounts-that-sign-in-with-amazon).

Use eero-api only with Eero accounts and networks that you own or administer.

## Acknowledgments

eero-api is a full rewrite inspired by [eero-client](https://github.com/343max/eero-client), created by GitHub user 343max.

## Next steps

- [Quick start](/getting-started/quick-start/): log in and list your devices.
- [Installation](/installation/): install with pip, uv, or from source, and set up credential storage on servers.
- [Use these docs with AI agents](/project/ai-agents/): machine-readable versions of this documentation.
