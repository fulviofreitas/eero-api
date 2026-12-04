---
title: "Dynamic DNS"
description: "EeroClient methods that enable or disable dynamic DNS on a network, with signatures, parameters, return values, and side effects."
sidebar:
  order: 8
---

These are `EeroClient` methods that wrap [`api.ddns`](/reference/domains/ddns/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`disable_ddns`](#disable_ddns) | Disable dynamic DNS. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`enable_ddns`](#enable_ddns) | Enable dynamic DNS. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### disable_ddns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Disable dynamic DNS.

```python
async def disable_ddns(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.ddns.disable`](/reference/domains/ddns/#disable).

### enable_ddns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable dynamic DNS.

```python
async def enable_ddns(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.ddns.enable`](/reference/domains/ddns/#enable).
