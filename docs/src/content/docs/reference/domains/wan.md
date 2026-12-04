---
title: "wan — WanAPI"
description: "WanAPI (api.wan) methods that read and set multi-static-IP and secondary WAN configuration, with signatures, parameters, return values, and side effects."
sidebar:
  label: "wan"
  order: 36
---

Access `WanAPI` as `api.wan` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/wan/).

## Methods

| Method | Description |
|---|---|
| [`get_multistaticip`](#get_multistaticip) | Get the network's multi-static-IP configuration. |
| [`set_device_secondary_wan_access`](#set_device_secondary_wan_access) | Set a single device's secondary-WAN access. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_multistaticip`](#set_multistaticip) | Set the network's multi-static-IP configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_secondary_wan_config`](#set_secondary_wan_config) | Set per-device secondary-WAN access. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_multistaticip

Get the network's multi-static-IP configuration.

```python
async def get_multistaticip(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `multistaticip` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroNotFoundException`: If the network has no multi-static-IP configuration
- `EeroAPIException`: If the API returns an error

GETs the network's `multistaticip` sub-resource on API version 2.3, whichever form `network_id` takes and even when `parent` publishes the link on another version. This is a verified read.

Note: on a network without the multi-static-IP feature, the API has been observed to return HTTP 404 with the error code `error.network.multistaticip_not_found`.

Called by [`EeroClient.get_multistaticip`](/reference/client/wan/#get_multistaticip).

### set_device_secondary_wan_access

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set a single device's secondary-WAN access.

```python
async def set_device_secondary_wan_access(
    network_id: str,
    mac: str,
    *,
    deny: bool,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `mac` | `str` | Required | The device's MAC address. |
| `deny` | `bool` | Required | True to deny the device secondary-WAN access, False to allow it. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `devices/{mac}` sub-resource on API version 2.3 with `{"secondary_wan_deny_access": bool}`.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_device_secondary_wan_access`](/reference/client/wan/#set_device_secondary_wan_access).

### set_multistaticip

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's multi-static-IP configuration.

```python
async def set_multistaticip(
    network_id: str,
    config: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `config` | `Mapping[str, Any]` | Required | The multi-static-IP configuration, forwarded to the API unchanged. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `multistaticip` sub-resource on API version 2.3 with `config` forwarded unchanged. The API declares `enabled`, `type`, `multistaticip_settings` (`router_ip`, `subnet_ip`, `subnet_mask`), and `multistaticip_settings_nat_portfwd` (`subnet_ip_start`, `subnet_ip_end`) as the fields for this endpoint; this method performs no validation of `config`'s keys or values.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_multistaticip` first, and only issue this write when the stored configuration differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_multistaticip`](/reference/client/wan/#set_multistaticip).

### set_secondary_wan_config

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set per-device secondary-WAN access.

```python
async def set_secondary_wan_config(
    network_id: str,
    config: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `config` | `Mapping[str, Any]` | Required | The secondary-WAN device configuration, forwarded to the API unchanged. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `devices/secondary_wan_config` sub-resource on API version 2.3 with `config` forwarded unchanged. The API declares `devices` (a list of `{"mac": ..., "secondary_wan_deny_access": ...}` entries) as the field for this endpoint; this method performs no validation of `config`'s keys or values.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on the sibling `networks/{id}/settings` endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_secondary_wan_config`](/reference/client/wan/#set_secondary_wan_config).
