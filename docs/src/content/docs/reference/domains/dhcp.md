---
title: "dhcp — DhcpAPI"
description: "DHCP / WAN connection settings API for Eero: the 4 public members of DhcpAPI (api.dhcp)."
sidebar:
  label: "dhcp"
  order: 10
---

`DhcpAPI` is reached as `api.dhcp` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DhcpAPI` |
| Module | `eero.api.dhcp` |
| Access | `api.dhcp` |

## Class docstring

DHCP / WAN connection settings API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

Reads for these settings stay in the network envelope returned by
`eero.api.networks.NetworksAPI.get_network` -- see `data.dhcp`,
`data.lease`, `data.connection`, `data.ip_settings`, and
`data.wan_type`.

## Members

| Member | Kind | Summary |
|---|---|---|
| [`set_connection_mode`](#set_connection_mode) | async | Set the network's WAN connection mode |
| [`set_dhcp`](#set_dhcp) | async | Set the network's DHCP configuration |
| [`set_nat_port_randomization`](#set_nat_port_randomization) | async | Enable or disable NAT port randomization |
| [`set_pppoe`](#set_pppoe) | async | Encrypt PPPoE credentials for an Eero device |

## Reference

### set_connection_mode

```python
async def set_connection_mode(
    network_id: str,
    mode: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's WAN connection mode - returns raw Eero API response.

Issues a JSON PUT to the network's `settings` link with
`{"connection": {"mode": ...}}`.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on this same
endpoint is confirmed to reboot every eero on the mesh. Treat
this write as capable of doing the same: read the current
configuration first, skip the write when it already matches,
and never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `mode`: `"BRIDGE"` or `"NAT"` -- the values declared for this field.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not `"BRIDGE"` or `"NAT"`
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_connection_mode`](/reference/client/dhcp/#set_connection_mode)

### set_dhcp

```python
async def set_dhcp(
    network_id: str,
    *,
    mode: Optional[str] = None,
    custom: Optional[Mapping[str, Any]] = None,
    custom_v2: Optional[Mapping[str, Any]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Live testing for [#136](https://github.com/fulviofreitas/eero-api/issues/136) confirmed that each DHCP write restarts every eero on the mesh, an outage of roughly eight minutes each time. Read the current configuration first, skip the write when it already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's DHCP configuration - returns raw Eero API response.

Issues a JSON PUT to the network's `settings` link with exactly
the `dhcp` sub-fields supplied among `mode`, `custom`, and
`custom_v2`.

:::caution
This is a settings-class write, and is now characterised, not
just suspected: live testing for issue [#136](https://github.com/fulviofreitas/eero-api/issues/136) confirmed that each
DHCP write restarts every eero on the mesh, an outage of roughly
eight minutes each time -- the same behaviour already confirmed
for the DNS write on this same endpoint. Read the current
configuration first (`eero.api.networks.NetworksAPI.get_network`),
skip the write when it already matches, and never retry a failed
write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `mode`: `"automatic"`, `"manual"`, or `"custom"`. `"manual"` is accepted for backward compatibility and mapped to the wire value the API actually accepts, `"custom"` -- the API refuses a literal `"manual"` with `400 dhcp.mode: error.form.enum.invalid` (see issue [#136](https://github.com/fulviofreitas/eero-api/issues/136)). Omitted from the request when `None`.
- `custom`: Manual lease-range fields, sent only for the keys supplied: `start_ip`, `end_ip`, `subnet_ip`, `subnet_mask`. Omitted from the request when `None`.
- `custom_v2`: Per-subnet lease-range fields, sent only for the keys supplied: `main`, `guest`, `subnetA`, `subnetB`, `supernet`. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not `"automatic"`, `"manual"`, or `"custom"`, no field is supplied, or `custom`/`custom_v2` carry a field the API does not declare here
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_dhcp`](/reference/client/dhcp/#set_dhcp)

### set_nat_port_randomization

```python
async def set_nat_port_randomization(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable NAT port randomization - returns raw Eero API response.

Issues a JSON PUT to the network's `settings` link with
`{"nat_port_randomization": bool}`.

:::caution
This is a settings-class write. Its side effects have not been
confirmed against a live network, and the DNS write on this same
endpoint is confirmed to reboot every eero on the mesh. Treat
this write as capable of doing the same: read the current
configuration first, skip the write when it already matches,
and never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable NAT port randomization, False to disable.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_nat_port_randomization`](/reference/client/dhcp/#set_nat_port_randomization)

### set_pppoe

```python
async def set_pppoe(
    eero_serial_or_id: str,
    *,
    username: str,
    password: str,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Encrypt PPPoE credentials for an Eero device - returns raw Eero API response.

Issues a JSON POST to the eero's `pppoe` sub-resource with
`{"pppoe": {"username": ..., "password": ...}}`. The response
carries the encrypted credential blob the API expects to receive
back on a subsequent DHCP/connection write; this method does not
interpret or forward that value anywhere. The password value is
never logged; the field name `password` is redacted by the secure
logger by convention.

:::caution
This write's side effects have not been confirmed against a
live network.
:::

**Parameters**

- `eero_serial_or_id`: A bare eero serial/ID, API-returned path, or absolute URL.
- `username`: The PPPoE username.
- `password`: The PPPoE password. Never logged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_pppoe`](/reference/client/dhcp/#set_pppoe)
