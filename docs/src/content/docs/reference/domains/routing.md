---
title: "routing — RoutingAPI"
description: "RoutingAPI (api.routing) methods that read a network's routing configuration, with signatures, parameters, return values, and side effects."
sidebar:
  label: "routing"
  order: 27
---

Access `RoutingAPI` as `api.routing` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/routing/).

## Methods

| Method | Description |
|---|---|
| [`get_routing`](#get_routing) | Get routing information. |

## Reference

### get_routing

Get routing information.

```python
async def get_routing(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to get routing info from. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `routing` link when supplied, after being pinned back to 2.2. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Pinned to API version 2.2 regardless of what version a parent envelope's published `routing` link names — a current `User-Agent` causes the API to publish this link on 2.3 (see issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)); the response shape is unchanged across versions, but this method is pinned for safety, the same as `get_support` and `get_forwards`.

Called by [`EeroClient.get_routing`](/reference/client/routing/#get_routing).
