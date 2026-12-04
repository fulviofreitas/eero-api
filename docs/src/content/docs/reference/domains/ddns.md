---
title: "ddns — DdnsAPI"
description: "Dynamic DNS (DDNS) enable/disable API for Eero: the 2 public members of DdnsAPI (api.ddns)."
sidebar:
  label: "ddns"
  order: 8
---

`DdnsAPI` is reached as `api.ddns` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DdnsAPI` |
| Module | `eero.api.ddns` |
| Access | `api.ddns` |

## Class docstring

Dynamic DNS (DDNS) enable/disable API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`disable`](#disable) | async | Disable dynamic DNS for a network |
| [`enable`](#enable) | async | Enable dynamic DNS for a network |

## Reference

### disable

```python
async def disable(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Disable dynamic DNS for a network - returns raw Eero API response.

Issues a PUT with no request body to the network's `ddns/disable`
sub-resource -- the API declares no fields for this endpoint.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read the network envelope's
`ddns` field (`eero.api.networks.NetworksAPI.get_network`)
first, and skip the write when DDNS is already disabled. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `ddns/disable` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.disable_ddns`](/reference/client/ddns/#disable_ddns)

### enable

```python
async def enable(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable dynamic DNS for a network - returns raw Eero API response.

Issues a PUT with no request body to the network's `ddns/enable`
sub-resource -- the API declares no fields for this endpoint.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read the network envelope's
`ddns` field (`eero.api.networks.NetworksAPI.get_network`)
first, and skip the write when DDNS is already enabled. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `ddns/enable` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.enable_ddns`](/reference/client/ddns/#enable_ddns)
