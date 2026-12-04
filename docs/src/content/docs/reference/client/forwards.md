---
title: "Port forwards"
description: "EeroClient methods that list, create, update, and delete port forwards, with signatures, parameters, return values, and side effects."
sidebar:
  order: 17
---

These are `EeroClient` methods that wrap [`api.forwards`](/reference/domains/forwards/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`create_forward`](#create_forward) | Create a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_forward`](#delete_forward) | Delete a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_forwards`](#get_forwards) | Get port forwards. |
| [`update_forward`](#update_forward) | Update a port forward. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### create_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create a port forward.

```python
async def create_forward(
    forward_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `forward_data` | `Dict[str, Any]` | Required | Forward body, passed through unchanged. The API's declared fields are `client_port`, `description`, `enabled`, `gateway_port`, `ip`, `protocol`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.forwards.create_forward`](/reference/domains/forwards/#create_forward).

### delete_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a port forward.

```python
async def delete_forward(
    forward_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `forward_id` | `str` | Required | ID of the forward. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.forwards.delete_forward`](/reference/domains/forwards/#delete_forward).

### get_forwards

Get port forwards.

```python
async def get_forwards(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.forwards.get_forwards`](/reference/domains/forwards/#get_forwards).

### update_forward

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a port forward.

```python
async def update_forward(
    forward_id: str,
    forward_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `forward_id` | `str` | Required | ID of the forward. |
| `forward_data` | `Dict[str, Any]` | Required | — |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.forwards.update_forward`](/reference/domains/forwards/#update_forward).
