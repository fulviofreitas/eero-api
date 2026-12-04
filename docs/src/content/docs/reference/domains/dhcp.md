---
title: "dhcp — DhcpAPI"
description: "DhcpAPI (api.dhcp) methods that set DHCP, PPPoE, the WAN connection mode, and NAT port randomization, with signatures, parameters, return values, and side effects."
sidebar:
  label: "dhcp"
  order: 10
---

Access `DhcpAPI` as `api.dhcp` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/dhcp/).

## Methods

| Method | Description |
|---|---|
| [`set_connection_mode`](#set_connection_mode) | Set the network's WAN connection mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dhcp`](#set_dhcp) | Set the network's DHCP configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_nat_port_randomization`](#set_nat_port_randomization) | Enable or disable NAT port randomization. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_pppoe`](#set_pppoe) | Encrypt PPPoE credentials for an Eero device. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### set_connection_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's WAN connection mode.

```python
async def set_connection_mode(
    network_id: str,
    mode: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `mode` | `str` | Required | `"BRIDGE"` or `"NAT"` — the values declared for this field. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not `"BRIDGE"` or `"NAT"`
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `settings` link with `{"connection": {"mode": ...}}`.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on this same endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_connection_mode`](/reference/client/dhcp/#set_connection_mode).

### set_dhcp

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's DHCP configuration.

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

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `mode` | `Optional[str]` | `None` | `"automatic"`, `"manual"`, or `"custom"`. `"manual"` is accepted for backward compatibility and mapped to the wire value the API actually accepts, `"custom"` — the API refuses a literal `"manual"` with `400 dhcp.mode: error.form.enum.invalid` (see issue [#136](https://github.com/fulviofreitas/eero-api/issues/136)). Omitted from the request when `None`. Keyword-only. |
| `custom` | `Optional[Mapping[str, Any]]` | `None` | Manual lease-range fields, sent only for the keys supplied: `start_ip`, `end_ip`, `subnet_ip`, `subnet_mask`. Omitted from the request when `None`. Keyword-only. |
| `custom_v2` | `Optional[Mapping[str, Any]]` | `None` | Per-subnet lease-range fields, sent only for the keys supplied: `main`, `guest`, `subnetA`, `subnetB`, `supernet`. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `mode` is not `"automatic"`, `"manual"`, or `"custom"`, no field is supplied, or `custom`/`custom_v2` carry a field the API does not declare here
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `settings` link with exactly the `dhcp` sub-fields supplied among `mode`, `custom`, and `custom_v2`.

**Warning:** This is a settings-class write, and is now characterized, not just suspected: live testing for issue [#136](https://github.com/fulviofreitas/eero-api/issues/136) confirmed that each DHCP write restarts every eero on the mesh, an outage of roughly eight minutes each time — the same behavior already confirmed for the DNS write on this same endpoint. Read the current configuration first (`eero.api.networks.NetworksAPI.get_network`), skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_dhcp`](/reference/client/dhcp/#set_dhcp).

### set_nat_port_randomization

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable NAT port randomization.

```python
async def set_nat_port_randomization(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable NAT port randomization, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `settings` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `settings` link with `{"nat_port_randomization": bool}`.

**Warning:** This is a settings-class write. Its side effects have not been confirmed against a live network, and the DNS write on this same endpoint is confirmed to reboot every eero on the mesh. Treat this write as capable of doing the same: read the current configuration first, skip the write when it already matches, and never retry a failed write in a loop.

Called by [`EeroClient.set_nat_port_randomization`](/reference/client/dhcp/#set_nat_port_randomization).

### set_pppoe

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Encrypt PPPoE credentials for an Eero device.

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

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON POST to the eero's `pppoe` sub-resource with `{"pppoe": {"username": ..., "password": ...}}`. The response carries the encrypted credential blob the API expects to receive back on a subsequent DHCP/connection write; this method does not interpret or forward that value anywhere. The password value is never logged; the field name `password` is redacted by the secure logger by convention.

**Warning:** This write's side effects have not been confirmed against a live network.

Called by [`EeroClient.set_pppoe`](/reference/client/dhcp/#set_pppoe).
