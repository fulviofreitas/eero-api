---
title: "DNS"
description: "EeroClient methods for DNS (api.dns): signatures, parameters, return values and side effects."
sidebar:
  order: 12
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.dns`](/reference/domains/dns/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`clear_custom_dns`](#clear_custom_dns) | Switch DNS back to automatic | explicit or preferred |
| [`get_dns_settings`](#get_dns_settings) | Get DNS settings | explicit or preferred |
| [`set_custom_dns`](#set_custom_dns) | Set custom DNS from a mixed IPv4/IPv6 list | explicit or preferred |
| [`set_custom_dns_ipv4`](#set_custom_dns_ipv4) | Set IPv4 custom DNS, leaving IPv6 untouched | explicit or preferred |
| [`set_custom_dns_ipv6`](#set_custom_dns_ipv6) | Set IPv6 custom DNS, leaving IPv4 untouched | explicit or preferred |
| [`set_dns_caching`](#set_dns_caching) | Set DNS caching | explicit or preferred |
| [`set_dns_mode`](#set_dns_mode) | Set DNS mode | explicit or preferred |

## Reference

### clear_custom_dns

```python
async def clear_custom_dns(
    family: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.clear_custom_dns` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Switch DNS back to automatic - returns raw Eero API response.

Non-destructive: the API retains the configured servers. Pass
family="ipv4" or "ipv6" to clear one family only.

**Wraps:** [`api.dns.clear_custom_dns`](/reference/domains/dns/#clear_custom_dns)

### get_dns_settings

```python
async def get_dns_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get DNS settings - returns raw Eero API response.

**Wraps:** [`api.dns.get_dns_settings`](/reference/domains/dns/#get_dns_settings)

### set_custom_dns

```python
async def set_custom_dns(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.set_custom_dns` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set custom DNS from a mixed IPv4/IPv6 list - returns raw Eero API response.

**Wraps:** [`api.dns.set_custom_dns`](/reference/domains/dns/#set_custom_dns)

### set_custom_dns_ipv4

```python
async def set_custom_dns_ipv4(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.set_custom_dns_ipv4` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set IPv4 custom DNS, leaving IPv6 untouched - returns raw Eero API response.

**Wraps:** [`api.dns.set_custom_dns_ipv4`](/reference/domains/dns/#set_custom_dns_ipv4)

### set_custom_dns_ipv6

```python
async def set_custom_dns_ipv6(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.set_custom_dns_ipv6` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set IPv6 custom DNS, leaving IPv4 untouched - returns raw Eero API response.

**Wraps:** [`api.dns.set_custom_dns_ipv6`](/reference/domains/dns/#set_custom_dns_ipv6)

### set_dns_caching

```python
async def set_dns_caching(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.set_dns_caching` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set DNS caching - returns raw Eero API response.

**Wraps:** [`api.dns.set_dns_caching`](/reference/domains/dns/#set_dns_caching)

### set_dns_mode

```python
async def set_dns_mode(
    mode: str,
    custom_servers: Optional[List[str]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Reboots every eero]
Every DNS write reboots the whole mesh: every eero restarts and all clients lose Wi-Fi and internet while they do (observed 2026-09-12). Read the current settings first and skip the write when they already match, never retry in a loop, and treat the 200 response as "accepted", not "settled": the reboot follows minutes later.
:::

:::note[Logs a WARNING]
The wrapped `api.dns.set_dns_mode` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set DNS mode - returns raw Eero API response.

**Wraps:** [`api.dns.set_dns_mode`](/reference/domains/dns/#set_dns_mode)
