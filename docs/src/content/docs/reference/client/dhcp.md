---
title: "DHCP and connection"
description: "EeroClient methods for DHCP and connection (api.dhcp): signatures, parameters, return values and side effects."
sidebar:
  order: 10
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.dhcp`](/reference/domains/dhcp/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`set_connection_mode`](#set_connection_mode) | Set the WAN connection mode (unverified; may reboot the mesh) | explicit or preferred |
| [`set_dhcp`](#set_dhcp) | Set DHCP configuration | explicit or preferred |
| [`set_nat_port_randomization`](#set_nat_port_randomization) | Set NAT port randomisation (unverified; may reboot the mesh) | explicit or preferred |
| [`set_pppoe`](#set_pppoe) | Set PPPoE credentials on an eero (unverified write) | — |

## Reference

### set_connection_mode

```python
async def set_connection_mode(
    mode: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.dhcp.set_connection_mode` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set the WAN connection mode - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.dhcp.set_connection_mode`](/reference/domains/dhcp/#set_connection_mode)

### set_dhcp

```python
async def set_dhcp(
    network_id: Optional[str] = None,
    *,
    mode: Optional[str] = None,
    custom: Optional[Mapping[str, Any]] = None,
    custom_v2: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Live testing for [#136](https://github.com/fulviofreitas/eero-api/issues/136) confirmed that each DHCP write restarts every eero on the mesh, an outage of roughly eight minutes each time. Read the current configuration first, skip the write when it already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.dhcp.set_dhcp` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set DHCP configuration - returns raw Eero API response.

Settings-class write confirmed (issue [#136](https://github.com/fulviofreitas/eero-api/issues/136)) to restart every eero on
the mesh -- roughly an eight-minute outage each time, the same
behaviour already confirmed for the DNS write on this endpoint. Read
the network first and skip when unchanged; never retry.

**Wraps:** [`api.dhcp.set_dhcp`](/reference/domains/dhcp/#set_dhcp)

### set_nat_port_randomization

```python
async def set_nat_port_randomization(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::caution[May reboot every eero]
This is a settings-class write whose side effects have not been confirmed. A DNS write on the same `settings` endpoint is confirmed to reboot every eero, so treat this write as capable of the same: read first, skip the write when the value already matches, and never retry in a loop.
:::

:::note[Logs a WARNING]
The wrapped `api.dhcp.set_nat_port_randomization` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set NAT port randomisation - raw response (unverified; may reboot the mesh).

**Wraps:** [`api.dhcp.set_nat_port_randomization`](/reference/domains/dhcp/#set_nat_port_randomization)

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
The wrapped `api.dhcp.set_pppoe` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set PPPoE credentials on an eero - returns raw Eero API response (unverified write).

**Wraps:** [`api.dhcp.set_pppoe`](/reference/domains/dhcp/#set_pppoe)
