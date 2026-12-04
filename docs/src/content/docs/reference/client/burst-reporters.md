---
title: "Burst reporters"
description: "EeroClient methods for Burst reporters (api.burst_reporters): signatures, parameters, return values and side effects."
sidebar:
  order: 6
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.burst_reporters`](/reference/domains/burst-reporters/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`create_burst_reporter`](#create_burst_reporter) | Request a live-usage burst for the network | explicit or preferred |

## Reference

### create_burst_reporter

```python
async def create_burst_reporter(
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.burst_reporters.create_burst_reporter` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Request a live-usage burst for the network - returns raw Eero API response.

POSTs the `""` body to the network's `burst_reporters` link. The
response carries `data.next_burst` (a timestamp string). About 12
seconds later the device list's `usage.down_mbps` and
`usage.up_mbps` carry fresh values; before the POST they are zero or
stale. This does not run a speed test and changes no setting. At most
one burst may be requested per minute per network.

To read a network-wide throughput figure: request a burst, wait roughly
12 seconds, read the devices with `get_devices(refresh_cache=True)`
and sum `usage.down_mbps` / `usage.up_mbps` across the devices
where `connected` is true.

Invalidates the cached device list, so a caller that polls faster than
the 60 s cache TTL should still pass `refresh_cache=True` on the
follow-up `get_devices`.

:::note
Live-verified 2026-10-20: the usage values refreshed within 12
seconds and had largely decayed again by 30 seconds, no WAN-level
usage field appeared on the network envelope, and no node
rebooted. Read the device list about 12 seconds after the POST,
not later. Never retry it in a loop.
:::

**Parameters**

- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}, "data": {"next_burst": "..."}}`

**Raises**

- `EeroException`: If no network ID is available

**Wraps:** [`api.burst_reporters.create_burst_reporter`](/reference/domains/burst-reporters/#create_burst_reporter)
