---
title: "support — SupportAPI"
description: "SupportAPI (api.support) methods that read support information and request support, with signatures, parameters, return values, and side effects."
sidebar:
  label: "support"
  order: 32
---

Access `SupportAPI` as `api.support` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/support/).

## Methods

| Method | Description |
|---|---|
| [`get_support`](#get_support) | Get support information. |
| [`request_support`](#request_support) | Request support. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_support

Get support information.

```python
async def get_support(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `support` link is used (after being pinned back to 2.2) instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `support` link, pinned to API version 2.2 regardless of what version a parent envelope's published link names: 2.3 returns a `contacts` array where 2.2 returns a flat object, and a current `User-Agent` causes the API to publish this link on 2.3 (see issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)).

Called by [`EeroClient.get_support`](/reference/client/support/#get_support).

### request_support

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Request support.

```python
async def request_support(
    network_id: str,
    request_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `request_data` | `Dict[str, Any]` | Required | Support request data, forwarded to the API unchanged. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `support` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs to the network's `support` link.

Called by [`EeroClient.request_support`](/reference/client/support/#request_support).
