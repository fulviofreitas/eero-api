---
title: "burst_reporters — BurstReportersAPI"
description: "Burst Reporters API for Eero: the 1 public members of BurstReportersAPI (api.burst_reporters)."
sidebar:
  label: "burst_reporters"
  order: 6
---

`BurstReportersAPI` is reached as `api.burst_reporters` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `BurstReportersAPI` |
| Module | `eero.api.burst_reporters` |
| Access | `api.burst_reporters` |

## Class docstring

Burst Reporters API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`create_burst_reporter`](#create_burst_reporter) | async | Request a live-usage burst for a network |

## Reference

### create_burst_reporter

```python
async def create_burst_reporter(
    network_id: str,
    reporter_data: Optional[Dict[str, Any]] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[Deprecated]
The reporter_data parameter of create_burst_reporter is deprecated and will be removed in 9.0.0; the API operation takes no body.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Request a live-usage burst for a network - returns raw Eero API response.

POSTs the two-character body `""` to the network's
`burst_reporters` link. The observed response shape is
`{"meta": ..., "data": {"next_burst": "<timestamp string>"}}`.

The observed effect is that, after a short settle (about 12
seconds), the device list's `usage.down_mbps` and
`usage.up_mbps` values are refreshed, whereas before the POST
they are zero or stale. This does not run a speed test and does
not change any setting. At most one burst may be requested per
minute per network.

:::note
Live-verified 2026-10-20: one POST returned 200 with
`data.next_burst`; 12 seconds later 103 of 116 connected
devices carried non-zero `usage` values (all were zero before),
the values had largely decayed again by 30 seconds, no WAN-level
usage field appeared on the network envelope, and no node's
reboot marker moved in the following five minutes. Read the
device list about 12 seconds after the POST, not later. Never
retry it in a loop. The check covered the `""` body only: a
deprecated non-empty `reporter_data` body remains
uncharacterised and still logs the warning.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `reporter_data`: Deprecated, removed in 9.0.0. The API operation takes no body. When supplied, a non-empty value is still forwarded unchanged as the JSON body; an empty value is ignored.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `burst_reporters` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_burst_reporter`](/reference/client/burst-reporters/#create_burst_reporter)
