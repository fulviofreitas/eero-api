---
title: "updates — UpdatesAPI"
description: "Updates API for Eero: the 3 public members of UpdatesAPI (api.updates)."
sidebar:
  label: "updates"
  order: 35
---

`UpdatesAPI` is reached as `api.updates` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `UpdatesAPI` |
| Module | `eero.api.updates` |
| Access | `api.updates` |

## Class docstring

Updates API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`apply_update`](#apply_update) | async | Apply a pending update |
| [`get_updates`](#get_updates) | async | Get update information |
| [`set_preferred_update_hour`](#set_preferred_update_hour) | async | Set the hour of day the network applies firmware updates |

## Reference

### apply_update

```python
async def apply_update(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Applying an update reboots every node on the network. Read `get_updates` first and only call this when an update is actually pending. Never retry on failure.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Apply a pending update - returns raw Eero API response.

Issues a POST with the two-character body `""` to the network's
`updates` link.

:::caution
This is a reboot-class write: applying an update reboots every
node on the network, and its request/response shape has not
been confirmed against a live network. Follow the
read-compare-skip discipline: read `get_updates` first, and only
issue this write when an update is actually pending. Never
retry on failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `updates` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.apply_update`](/reference/client/updates/#apply_update)

### get_updates

```python
async def get_updates(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get update information - returns raw Eero API response.

GETs the network's `updates` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `updates` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_updates`](/reference/client/updates/#get_updates)

### set_preferred_update_hour

```python
async def set_preferred_update_hour(network_id: str, hour: int) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the hour of day the network applies firmware updates.

POSTs JSON `{"preferred_update_hour": hour}` to
`networks/{id}/updates/preferred_update_hour`. The network envelope
publishes no link to this resource, so the path is built from the
template. The current value is readable from the network envelope's
`updates.preferred_update_hour`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `hour`: Hour of day in the network's timezone, `0` (midnight to 1am) through `23` (11pm to midnight).

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If `hour` is not an int from 0 to 23
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_preferred_update_hour`](/reference/client/updates/#set_preferred_update_hour)
