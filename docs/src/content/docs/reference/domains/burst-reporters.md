---
title: "burst_reporters — BurstReportersAPI"
description: "BurstReportersAPI (api.burst_reporters) methods that request a live-usage burst that refreshes per-device throughput, with signatures, parameters, return values, and side effects."
sidebar:
  label: "burst_reporters"
  order: 6
---

Access `BurstReportersAPI` as `api.burst_reporters` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/burst-reporters/).

## Methods

| Method | Description |
|---|---|
| [`create_burst_reporter`](#create_burst_reporter) | Request a live-usage burst for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### create_burst_reporter

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Request a live-usage burst for a network.

```python
async def create_burst_reporter(
    network_id: str,
    reporter_data: Optional[Dict[str, Any]] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[Deprecated]
The `reporter_data` parameter of `create_burst_reporter` is deprecated and will be removed in 9.0.0; the API operation takes no body.
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `reporter_data` | `Optional[Dict[str, Any]]` | `None` | Deprecated, removed in 9.0.0. The API operation takes no body. When supplied, a non-empty value is still forwarded unchanged as the JSON body; an empty value is ignored. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `burst_reporters` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs the two-character body `""` to the network's `burst_reporters` link. The observed response shape is `{"meta": ..., "data": {"next_burst": "<timestamp string>"}}`.

The observed effect is that, after a short settle (about 12 seconds), the device list's `usage.down_mbps` and `usage.up_mbps` values are refreshed, whereas before the POST they are zero or stale. This does not run a speed test and does not change any setting. At most one burst may be requested per minute per network.

**Note:** Live-verified 2026-10-20: one POST returned 200 with `data.next_burst`; 12 seconds later 103 of 116 connected devices carried non-zero `usage` values (all were zero before), the values had largely decayed again by 30 seconds, no WAN-level usage field appeared on the network envelope, and no node's reboot marker moved in the following five minutes. Read the device list about 12 seconds after the POST, not later. Never retry it in a loop. The check covered the `""` body only: a deprecated non-empty `reporter_data` body remains uncharacterized and still logs the warning.

Called by [`EeroClient.create_burst_reporter`](/reference/client/burst-reporters/#create_burst_reporter).
