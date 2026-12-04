---
title: "Subnets"
description: "EeroClient methods that read, set, and delete subnet configuration and per-subnet content filters, with signatures, parameters, return values, and side effects."
sidebar:
  order: 31
---

These are `EeroClient` methods that wrap [`api.subnets`](/reference/domains/subnets/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`delete_subnet`](#delete_subnet) | Delete a subnet. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_subnet_content_filters`](#get_subnet_content_filters) | Get a subnet's content filters. |
| [`get_subnets_config`](#get_subnets_config) | Get the subnets configuration (verified read). |
| [`set_subnet_content_filters`](#set_subnet_content_filters) | Set subnet content filters. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_subnets_config`](#set_subnets_config) | Set the subnets configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### delete_subnet

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a subnet.

```python
async def delete_subnet(
    subnet_type: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `subnet_type` | `str` | Required | The subnet type to delete, as returned in `get_config`'s `subnet_type` field. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.subnets.delete_subnet`](/reference/domains/subnets/#delete_subnet).

### get_subnet_content_filters

Get a subnet's content filters.

```python
async def get_subnet_content_filters(
    subnet_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `subnet_id` | `str` | Required | The subnet's bare ID, as returned in `get_config`'s `subnet_id` field. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.subnets.get_content_filters`](/reference/domains/subnets/#get_content_filters).

### get_subnets_config

Get the subnets configuration (verified read).

```python
async def get_subnets_config(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.subnets.get_config`](/reference/domains/subnets/#get_config).

### set_subnet_content_filters

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set subnet content filters.

```python
async def set_subnet_content_filters(
    filters: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `filters` | `Mapping[str, Any]` | Required | The content-filters payload, forwarded to the API unchanged. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.subnets.set_content_filters`](/reference/domains/subnets/#set_content_filters).

### set_subnets_config

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the subnets configuration.

```python
async def set_subnets_config(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `config` | `Mapping[str, Any]` | Required | The subnet configuration, forwarded to the API unchanged. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.subnets.set_config`](/reference/domains/subnets/#set_config).
