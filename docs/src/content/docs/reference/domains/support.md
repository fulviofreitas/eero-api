---
title: "support — SupportAPI"
description: "Support API for Eero: the 2 public members of SupportAPI (api.support)."
sidebar:
  label: "support"
  order: 32
---

`SupportAPI` is reached as `api.support` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `SupportAPI` |
| Module | `eero.api.support` |
| Access | `api.support` |

## Class docstring

Support API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_support`](#get_support) | async | Get support information |
| [`request_support`](#request_support) | async | Request support |

## Reference

### get_support

```python
async def get_support(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get support information - returns raw Eero API response.

GETs the network's `support` link, pinned to API version 2.2
regardless of what version a parent envelope's published link
names: 2.3 returns a `contacts` array where 2.2 returns a flat
object, and a current `User-Agent` causes the API to publish this
link on 2.3 (see issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)).

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `support` link is used (after being pinned back to 2.2) instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_support`](/reference/client/support/#get_support)

### request_support

```python
async def request_support(
    network_id: str,
    request_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Request support - returns raw Eero API response.

POSTs to the network's `support` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `request_data`: Support request data, forwarded to the API unchanged.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `support` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.request_support`](/reference/client/support/#request_support)
