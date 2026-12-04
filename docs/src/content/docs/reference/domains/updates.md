---
title: "updates — UpdatesAPI"
description: "UpdatesAPI (api.updates) methods that read firmware update status, apply updates, and set the preferred update hour, with signatures, parameters, return values, and side effects."
sidebar:
  label: "updates"
  order: 35
---

Access `UpdatesAPI` as `api.updates` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/updates/).

## Methods

| Method | Description |
|---|---|
| [`apply_update`](#apply_update) | Apply a pending update. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_updates`](#get_updates) | Get update information. |
| [`set_preferred_update_hour`](#set_preferred_update_hour) | Set the hour of day the network applies firmware updates. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### apply_update

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Apply a pending update.

```python
async def apply_update(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `updates` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` to the network's `updates` link.

**Warning:** This is a reboot-class write: applying an update reboots every node on the network, and its request/response shape has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_updates` first, and only issue this write when an update is actually pending. Never retry on failure.

Called by [`EeroClient.apply_update`](/reference/client/updates/#apply_update).

### get_updates

Get update information.

```python
async def get_updates(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `updates` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `updates` link.

Called by [`EeroClient.get_updates`](/reference/client/updates/#get_updates).

### set_preferred_update_hour

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the hour of day the network applies firmware updates.

```python
async def set_preferred_update_hour(
    network_id: str,
    hour: int,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `hour` | `int` | Required | Hour of day in the network's timezone, `0` (midnight to 1am) through `23` (11pm to midnight). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If `hour` is not an int from 0 to 23
- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs JSON `{"preferred_update_hour": hour}` to `networks/{id}/updates/preferred_update_hour`. The network envelope publishes no link to this resource, so the path is built from the template. The current value is readable from the network envelope's `updates.preferred_update_hour`.

Called by [`EeroClient.set_preferred_update_hour`](/reference/client/updates/#set_preferred_update_hour).
