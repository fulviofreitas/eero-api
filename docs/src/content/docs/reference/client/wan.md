---
title: "WAN"
description: "EeroClient methods that read and set multi-static-IP and secondary WAN configuration, with signatures, parameters, return values, and side effects."
sidebar:
  order: 36
---

These are `EeroClient` methods that wrap [`api.wan`](/reference/domains/wan/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_multistaticip`](#get_multistaticip) | Get the multi-static-IP configuration. |
| [`set_device_secondary_wan_access`](#set_device_secondary_wan_access) | Allow or deny a device's secondary WAN access. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_multistaticip`](#set_multistaticip) | Set the multi-static-IP configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_secondary_wan_config`](#set_secondary_wan_config) | Set the secondary WAN configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_multistaticip

Get the multi-static-IP configuration.

```python
async def get_multistaticip(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

The API answers 404 with `error.network.multistaticip_not_found` on a network without the feature.

Wraps [`api.wan.get_multistaticip`](/reference/domains/wan/#get_multistaticip).

### set_device_secondary_wan_access

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow or deny a device's secondary WAN access.

```python
async def set_device_secondary_wan_access(
    mac: str,
    *,
    deny: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mac` | `str` | Required | The device's MAC address. |
| `deny` | `bool` | Required | True to deny the device secondary-WAN access, False to allow it. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.wan.set_device_secondary_wan_access`](/reference/domains/wan/#set_device_secondary_wan_access).

### set_multistaticip

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the multi-static-IP configuration.

```python
async def set_multistaticip(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `config` | `Mapping[str, Any]` | Required | The multi-static-IP configuration, forwarded to the API unchanged. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.wan.set_multistaticip`](/reference/domains/wan/#set_multistaticip).

### set_secondary_wan_config

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the secondary WAN configuration.

```python
async def set_secondary_wan_config(
    config: Mapping[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `config` | `Mapping[str, Any]` | Required | The secondary-WAN device configuration, forwarded to the API unchanged. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.wan.set_secondary_wan_config`](/reference/domains/wan/#set_secondary_wan_config).
