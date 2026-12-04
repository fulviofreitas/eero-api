---
title: "wan — WanAPI"
description: "Multi-static-IP and secondary WAN configuration API for Eero: the 4 public members of WanAPI (api.wan)."
sidebar:
  label: "wan"
  order: 36
---

`WanAPI` is reached as `api.wan` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `WanAPI` |
| Module | `eero.api.wan` |
| Access | `api.wan` |

## Class docstring

Multi-static-IP and secondary WAN configuration API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_multistaticip`](#get_multistaticip) | async | Get the network's multi-static-IP configuration |
| [`set_device_secondary_wan_access`](#set_device_secondary_wan_access) | async | Set a single device's secondary-WAN access |
| [`set_multistaticip`](#set_multistaticip) | async | Set the network's multi-static-IP configuration |
| [`set_secondary_wan_config`](#set_secondary_wan_config) | async | Set per-device secondary-WAN access |

## Reference

### get_multistaticip

```python
async def get_multistaticip(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's multi-static-IP configuration - returns raw Eero API response.

GETs the network's `multistaticip` sub-resource on API version
2.3, whichever form `network_id` takes and even when `parent`
publishes the link on another version. This is a verified read.

**Note:** on a network without the multi-static-IP feature, the API has
been observed to return HTTP 404 with the error code
`error.network.multistaticip_not_found`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `multistaticip` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroNotFoundException`: If the network has no multi-static-IP configuration
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_multistaticip`](/reference/client/wan/#get_multistaticip)

### set_device_secondary_wan_access

```python
async def set_device_secondary_wan_access(
    network_id: str,
    mac: str,
    *,
    deny: bool,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set a single device's secondary-WAN access - returns raw Eero API response.

Issues a JSON PUT to the network's `devices/{mac}` sub-resource on
API version 2.3 with `{"secondary_wan_deny_access": bool}`.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `mac`: The device's MAC address.
- `deny`: True to deny the device secondary-WAN access, False to allow it.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_device_secondary_wan_access`](/reference/client/wan/#set_device_secondary_wan_access)

### set_multistaticip

```python
async def set_multistaticip(
    network_id: str,
    config: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's multi-static-IP configuration - returns raw Eero API response.

Issues a JSON PUT to the network's `multistaticip` sub-resource on
API version 2.3 with `config` forwarded unchanged. The API
declares `enabled`, `type`, `multistaticip_settings`
(`router_ip`, `subnet_ip`, `subnet_mask`), and
`multistaticip_settings_nat_portfwd` (`subnet_ip_start`,
`subnet_ip_end`) as the fields for this endpoint; this method
performs no validation of `config`'s keys or values.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_multistaticip`
first, and only issue this write when the stored configuration
differs from the desired one. Never retry a failed write in a
loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `config`: The multi-static-IP configuration, forwarded to the API unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_multistaticip`](/reference/client/wan/#set_multistaticip)

### set_secondary_wan_config

```python
async def set_secondary_wan_config(
    network_id: str,
    config: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set per-device secondary-WAN access - returns raw Eero API response.

Issues a JSON PUT to the network's
`devices/secondary_wan_config` sub-resource on API version 2.3
with `config` forwarded unchanged. The API declares `devices`
(a list of `{"mac": ..., "secondary_wan_deny_access": ...}`
entries) as the field for this endpoint; this method performs no
validation of `config`'s keys or values.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on the
sibling `networks/{id}/settings` endpoint is confirmed to
reboot every eero on the mesh. Treat this write as capable of
doing the same: read the current configuration first, skip the
write when it already matches, and never retry a failed write
in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `config`: The secondary-WAN device configuration, forwarded to the API unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_secondary_wan_config`](/reference/client/wan/#set_secondary_wan_config)
