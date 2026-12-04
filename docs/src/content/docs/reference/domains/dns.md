---
title: "dns — DnsAPI"
description: "DNS Settings API for Eero: the 7 public members of DnsAPI (api.dns)."
sidebar:
  label: "dns"
  order: 12
---

`DnsAPI` is reached as `api.dns` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `DnsAPI` |
| Module | `eero.api.dns` |
| Access | `api.dns` |

## Class docstring

DNS Settings API for Eero.

Manages custom DNS servers (IPv4 and IPv6 independently), DNS caching, and
the per-family automatic/custom mode selector.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`clear_custom_dns`](#clear_custom_dns) | async | Switch DNS back to automatic |
| [`get_dns_settings`](#get_dns_settings) | async | Get DNS configuration for a network |
| [`set_custom_dns`](#set_custom_dns) | async | Set custom DNS servers from a mixed list |
| [`set_custom_dns_ipv4`](#set_custom_dns_ipv4) | async | Set the IPv4 custom DNS servers, leaving IPv6 untouched |
| [`set_custom_dns_ipv6`](#set_custom_dns_ipv6) | async | Set the IPv6 custom DNS servers, leaving IPv4 untouched |
| [`set_dns_caching`](#set_dns_caching) | async | Enable or disable DNS caching |
| [`set_dns_mode`](#set_dns_mode) | async | Set DNS mode for the network |

## Reference

### clear_custom_dns

```python
async def clear_custom_dns(
    network_id: str,
    family: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Switch DNS back to automatic - returns raw Eero API response.

This is non-destructive: the API retains the configured servers rather
than discarding them, mirroring the eero app's "ISP DNS (Default)"
option. Live-verified on 2026-09-12 — a mode-only write to `automatic`
left `dns.custom.ips` intact, and `set_dns_mode("custom")` with no
servers brought them straight back.

To re-enable the stored servers, call `set_dns_mode` with
`mode="custom"` and no `custom_servers`.

**Parameters**

- `network_id`: ID of the network
- `family`: "ipv4" or "ipv6" to clear a single family, or None (the default) to switch both to automatic.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If family is not "ipv4", "ipv6", or None
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.clear_custom_dns`](/reference/client/dns/#clear_custom_dns)

### get_dns_settings

```python
async def get_dns_settings(network_id: str) -> Dict[str, Any]: ...
```

Get DNS configuration for a network - returns raw Eero API response.

DNS settings are part of the network resource. The relevant paths are:

- `data.dns.mode` — "custom" or "automatic" (the IPv4 selector)
- `data.dns.custom.ips` — configured IPv4 servers, retained even when
  the mode is "automatic"
- `data.dns.parent.ips` — the ISP-provided upstream resolvers
- `data.dns.caching` — DNS caching on/off
- `data.ipv6.name_servers.mode` — the IPv6 selector
- `data.ipv6.name_servers.custom` — configured IPv6 servers, stored in
  fully expanded form (`2606:4700:4700:0:0:0:0:1111`)

**Parameters**

- `network_id`: ID of the network

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_dns_settings`](/reference/client/dns/#get_dns_settings)

### set_custom_dns

```python
async def set_custom_dns(
    network_id: str,
    dns_servers: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set custom DNS servers from a mixed list - returns raw Eero API response.

The list may contain IPv4 and/or IPv6 literals. They are partitioned by
family, and each family that is represented is written to its own field
and switched to custom mode. **A family not represented in the list is
left untouched** — an IPv4-only list does not alter IPv6, and vice versa.
Use `clear_custom_dns` to switch a family back to automatic.

To address a single family explicitly, prefer `set_custom_dns_ipv4` or
`set_custom_dns_ipv6`.

**Parameters**

- `network_id`: ID of the network
- `dns_servers`: DNS server IPs, at most MAX_DNS_SERVERS_PER_FAMILY per address family. e.g. ["1.1.1.1", "1.0.0.1", "2606:4700:4700::1111"]

**Returns:** Raw API response from the final write: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IP literal, or a family exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_custom_dns`](/reference/client/dns/#set_custom_dns)

### set_custom_dns_ipv4

```python
async def set_custom_dns_ipv4(
    network_id: str,
    dns_servers: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the IPv4 custom DNS servers, leaving IPv6 untouched.

**Parameters**

- `network_id`: ID of the network
- `dns_servers`: IPv4 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IPv4 literal, or the list exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_custom_dns_ipv4`](/reference/client/dns/#set_custom_dns_ipv4)

### set_custom_dns_ipv6

```python
async def set_custom_dns_ipv6(
    network_id: str,
    dns_servers: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the IPv6 custom DNS servers, leaving IPv4 untouched.

**Note:** the API stores IPv6 addresses in fully expanded form, so a value
written as `2606:4700:4700::1111` reads back as
`2606:4700:4700:0:0:0:0:1111`. Compare via `ipaddress.IPv6Address`,
never by string equality.

**Parameters**

- `network_id`: ID of the network
- `dns_servers`: IPv6 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If an entry is not a valid IPv6 literal, or the list exceeds MAX_DNS_SERVERS_PER_FAMILY
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_custom_dns_ipv6`](/reference/client/dns/#set_custom_dns_ipv6)

### set_dns_caching

```python
async def set_dns_caching(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Enable or disable DNS caching - returns raw Eero API response.

**Parameters**

- `network_id`: The network's bare ID, path, or absolute URL.
- `enabled`: True to enable DNS caching, False to disable
- `parent`: The cached network envelope, if the caller has one. Preferred to resolve the `settings` link when supplied.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_dns_caching`](/reference/client/dns/#set_dns_caching)

### set_dns_mode

```python
async def set_dns_mode(
    network_id: str,
    mode: str,
    custom_servers: Optional[List[str]] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set DNS mode for the network - returns raw Eero API response.

Omitting `custom_servers` with `mode="custom"` re-enables the servers
already stored on the network, without resupplying them. This is the
inverse of `clear_custom_dns` and mirrors toggling the eero app's radio
back to "Custom DNS": the API retains the server lists across a switch to
automatic, so the mode flip alone is enough to bring them back.

Named provider presets are deliberately not offered here. The API serves
its own provider catalogue at `data.dns.default_test_servers` (read it
via `get_dns_settings`), with IPv4 and IPv6 addresses per provider. A
hardcoded copy in the SDK would duplicate server-owned data and go stale.
Build a preset picker from that catalogue and pass the addresses as
`custom_servers`.

**Parameters**

- `network_id`: ID of the network
- `mode`: "auto"/"automatic" or "custom"
- `custom_servers`: DNS servers to set. May mix IPv4 and IPv6 literals. Omit to re-enable the servers already stored on the network.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If the mode is unrecognised or a server entry is invalid
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_dns_mode`](/reference/client/dns/#set_dns_mode)
