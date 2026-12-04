---
title: "routing — RoutingAPI"
description: "Routing API for Eero: the 1 public members of RoutingAPI (api.routing)."
sidebar:
  label: "routing"
  order: 27
---

`RoutingAPI` is reached as `api.routing` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `RoutingAPI` |
| Module | `eero.api.routing` |
| Access | `api.routing` |

## Class docstring

Routing API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_routing`](#get_routing) | async | Get routing information |

## Reference

### get_routing

```python
async def get_routing(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get routing information - returns raw Eero API response.

Pinned to API version 2.2 regardless of what version a parent
envelope's published `routing` link names -- a current
`User-Agent` causes the API to publish this link on 2.3 (see
issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)); the response shape is unchanged across versions, but
this method is pinned for safety, the same as `get_support` and
`get_forwards`.

**Parameters**

- `network`: ID of the network to get routing info from.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `routing` link when supplied, after being pinned back to 2.2. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_routing`](/reference/client/routing/#get_routing)
