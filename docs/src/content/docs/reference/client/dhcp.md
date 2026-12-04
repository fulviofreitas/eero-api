---
title: "DHCP and connection"
description: "EeroClient methods that set DHCP, PPPoE, the WAN connection mode, and NAT port randomization, with signatures, parameters, return values, and side effects."
sidebar:
  order: 10
---

These are `EeroClient` methods that wrap [`api.dhcp`](/reference/domains/dhcp/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`set_connection_mode`](#set_connection_mode) | Set the WAN connection mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dhcp`](#set_dhcp) | Set DHCP configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nat_port_randomization`](#set_nat_port_randomization) | Set NAT port randomization. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_pppoe`](#set_pppoe) | Set PPPoE credentials on an eero. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### set_connection_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the WAN connection mode.

```python
async def set_connection_mode(
    mode: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mode` | `str` | Required | `"BRIDGE"` or `"NAT"` — the values declared for this field. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dhcp.set_connection_mode`](/reference/domains/dhcp/#set_connection_mode).

### set_dhcp

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set DHCP configuration.

```python
async def set_dhcp(
    network_id: Optional[str] = None,
    *,
    mode: Optional[str] = None,
    custom: Optional[Mapping[str, Any]] = None,
    custom_v2: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `mode` | `Optional[str]` | `None` | `"automatic"`, `"manual"`, or `"custom"`. `"manual"` is accepted for backward compatibility and mapped to the wire value the API actually accepts, `"custom"` — the API refuses a literal `"manual"` with `400 dhcp.mode: error.form.enum.invalid` (see issue [#136](https://github.com/fulviofreitas/eero-api/issues/136)). Omitted from the request when `None`. Keyword-only. |
| `custom` | `Optional[Mapping[str, Any]]` | `None` | Manual lease-range fields, sent only for the keys supplied: `start_ip`, `end_ip`, `subnet_ip`, `subnet_mask`. Omitted from the request when `None`. Keyword-only. |
| `custom_v2` | `Optional[Mapping[str, Any]]` | `None` | Per-subnet lease-range fields, sent only for the keys supplied: `main`, `guest`, `subnetA`, `subnetB`, `supernet`. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Settings-class write confirmed (issue [#136](https://github.com/fulviofreitas/eero-api/issues/136)) to restart every eero on the mesh — roughly an eight-minute outage each time, the same behavior already confirmed for the DNS write on this endpoint. Read the network first and skip when unchanged; never retry.

Wraps [`api.dhcp.set_dhcp`](/reference/domains/dhcp/#set_dhcp).

### set_nat_port_randomization

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set NAT port randomization.

```python
async def set_nat_port_randomization(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable NAT port randomization, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dhcp.set_nat_port_randomization`](/reference/domains/dhcp/#set_nat_port_randomization).

### set_pppoe

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set PPPoE credentials on an eero.

```python
async def set_pppoe(
    eero_serial_or_id: str,
    *,
    username: str,
    password: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `eero_serial_or_id` | `str` | Required | A bare eero serial/ID, API-returned path, or absolute URL. |
| `username` | `str` | Required | The PPPoE username. Keyword-only. |
| `password` | `str` | Required | The PPPoE password. Never logged. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dhcp.set_pppoe`](/reference/domains/dhcp/#set_pppoe).
