---
title: "Burst reporters"
description: "EeroClient methods that request a live-usage burst that refreshes per-device throughput, with signatures, parameters, return values, and side effects."
sidebar:
  order: 6
---

These are `EeroClient` methods that wrap [`api.burst_reporters`](/reference/domains/burst-reporters/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`create_burst_reporter`](#create_burst_reporter) | Request a live-usage burst for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### create_burst_reporter

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Request a live-usage burst for the network.

```python
async def create_burst_reporter(
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"next_burst": "..."}}`

**Raises**

- `EeroException`: If no network ID is available

POSTs the `""` body to the network's `burst_reporters` link. The response carries `data.next_burst` (a timestamp string). About 12 seconds later the device list's `usage.down_mbps` and `usage.up_mbps` carry fresh values; before the POST they are zero or stale. This does not run a speed test and changes no setting. At most one burst may be requested per minute per network.

To read a network-wide throughput figure: request a burst, wait roughly 12 seconds, read the devices with `get_devices(refresh_cache=True)` and sum `usage.down_mbps` / `usage.up_mbps` across the devices where `connected` is true.

Invalidates the cached device list, so a caller that polls faster than the 60 s cache TTL should still pass `refresh_cache=True` on the follow-up `get_devices`.

**Note:** Live-verified 2026-10-20: the usage values refreshed within 12 seconds and had largely decayed again by 30 seconds, no WAN-level usage field appeared on the network envelope, and no node rebooted. Read the device list about 12 seconds after the POST, not later. Never retry it in a loop.

Wraps [`api.burst_reporters.create_burst_reporter`](/reference/domains/burst-reporters/#create_burst_reporter).
