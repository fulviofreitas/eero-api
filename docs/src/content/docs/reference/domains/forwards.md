---
title: "forwards — ForwardsAPI"
description: "ForwardsAPI (api.forwards) methods that list, create, update, and delete port forwards, with signatures, parameters, return values, and side effects."
sidebar:
  label: "forwards"
  order: 17
---

Access `ForwardsAPI` as `api.forwards` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/forwards/).

## Methods

| Method | Description |
|---|---|
| [`create_forward`](#create_forward) | Create a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_forward`](#delete_forward) | Delete a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_forwards`](#get_forwards) | Get port forwards. |
| [`update_forward`](#update_forward) | Update a port forward via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### create_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create a port forward.

```python
async def create_forward(
    network: str,
    forward_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network. |
| `forward_data` | `Dict[str, Any]` | Required | Forward body, passed through unchanged. The API's declared fields are `client_port`, `description`, `enabled`, `gateway_port`, `ip`, `protocol`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `forwards` link when supplied. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.create_forward`](/reference/client/forwards/#create_forward).

### delete_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a port forward.

```python
async def delete_forward(
    network: str,
    forward: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network. |
| `forward` | `str` | Required | The forward's bare ID, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.delete_forward`](/reference/client/forwards/#delete_forward).

### get_forwards

Get port forwards.

```python
async def get_forwards(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to get forwards from. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `forwards` link when supplied, after being pinned back to 2.2. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Pinned to API version 2.2 regardless of what version a parent envelope's published `forwards` link names — a current `User-Agent` causes the API to publish this link on 2.3 (see issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)); the response shape is unchanged across versions, but this method is pinned for safety, the same as `get_support` and `get_routing`.

Called by [`EeroClient.get_forwards`](/reference/client/forwards/#get_forwards).

### update_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a port forward via its own URL.

```python
async def update_forward(
    forward: Any,
    data: Dict[str, Any],
    *,
    network: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `forward` | `Any` | Required | The forward's bare ID (requires `network`), its own path/absolute URL, or its cached envelope. |
| `data` | `Dict[str, Any]` | Required | Forward body, passed through unchanged. |
| `network` | `Optional[str]` | `None` | ID of the network the forward belongs to. Required only when `forward` is a bare ID. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `forward` cannot be resolved to a URL
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.update_forward`](/reference/client/forwards/#update_forward).
