---
title: "Support"
description: "EeroClient methods that read support information and request support, with signatures, parameters, return values, and side effects."
sidebar:
  order: 32
---

These are `EeroClient` methods that wrap [`api.support`](/reference/domains/support/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_support`](#get_support) | Get support info. |
| [`request_support`](#request_support) | Request support for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_support

Get support info.

```python
async def get_support(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.support.get_support`](/reference/domains/support/#get_support).

### request_support

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Request support for the network.

```python
async def request_support(
    request_data: Dict[str, Any],
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `request_data` | `Dict[str, Any]` | Required | The support request body, sent as given. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available

`request_data` is forwarded unchanged. The SDK doesn't know which fields the API accepts, so you must validate them.

**Warning:** This write has not been confirmed against a live network. Never retry it in a loop.

Wraps [`api.support.request_support`](/reference/domains/support/#request_support).
