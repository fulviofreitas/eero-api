---
title: "DNS"
description: "EeroClient methods that read DNS settings and set custom IPv4 and IPv6 servers, DNS caching, and the DNS mode, with signatures, parameters, return values, and side effects."
sidebar:
  order: 12
---

These are `EeroClient` methods that wrap [`api.dns`](/reference/domains/dns/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`clear_custom_dns`](#clear_custom_dns) | Switch DNS back to automatic. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_dns_settings`](#get_dns_settings) | Get DNS settings. |
| [`set_custom_dns`](#set_custom_dns) | Set custom DNS from a mixed IPv4/IPv6 list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_custom_dns_ipv4`](#set_custom_dns_ipv4) | Set IPv4 custom DNS, leaving IPv6 untouched. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_custom_dns_ipv6`](#set_custom_dns_ipv6) | Set IPv6 custom DNS, leaving IPv4 untouched. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dns_caching`](#set_dns_caching) | Set DNS caching. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_dns_mode`](#set_dns_mode) | Set DNS mode. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### clear_custom_dns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch DNS back to automatic.

```python
async def clear_custom_dns(
    family: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `family` | `Optional[str]` | `None` | "ipv4" or "ipv6" to clear a single family, or None (the default) to switch both to automatic. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Non-destructive: the API retains the configured servers. Pass family="ipv4" or "ipv6" to clear one family only.

Wraps [`api.dns.clear_custom_dns`](/reference/domains/dns/#clear_custom_dns).

### get_dns_settings

Get DNS settings.

```python
async def get_dns_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.get_dns_settings`](/reference/domains/dns/#get_dns_settings).

### set_custom_dns

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set custom DNS from a mixed IPv4/IPv6 list.

```python
async def set_custom_dns(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `dns_servers` | `List[str]` | Required | DNS server IPs, at most MAX_DNS_SERVERS_PER_FAMILY per address family. e.g. ["1.1.1.1", "1.0.0.1", "2606:4700:4700::1111"]. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.set_custom_dns`](/reference/domains/dns/#set_custom_dns).

### set_custom_dns_ipv4

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set IPv4 custom DNS, leaving IPv6 untouched.

```python
async def set_custom_dns_ipv4(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `dns_servers` | `List[str]` | Required | IPv4 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.set_custom_dns_ipv4`](/reference/domains/dns/#set_custom_dns_ipv4).

### set_custom_dns_ipv6

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set IPv6 custom DNS, leaving IPv4 untouched.

```python
async def set_custom_dns_ipv6(
    dns_servers: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `dns_servers` | `List[str]` | Required | IPv6 server IPs, at most MAX_DNS_SERVERS_PER_FAMILY. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.set_custom_dns_ipv6`](/reference/domains/dns/#set_custom_dns_ipv6).

### set_dns_caching

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set DNS caching.

```python
async def set_dns_caching(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable DNS caching, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.set_dns_caching`](/reference/domains/dns/#set_dns_caching).

### set_dns_mode

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--reboot" title="Restarts every eero on the network">restarts mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set DNS mode.

```python
async def set_dns_mode(
    mode: str,
    custom_servers: Optional[List[str]] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::danger[Restarts the mesh]
Every eero on the network restarts and connected clients disconnect. Make the write conditional on the current state and never retry it in a loop; see [Network settings](/guides/network-settings/).
:::

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `mode` | `str` | Required | "auto"/"automatic" or "custom". |
| `custom_servers` | `Optional[List[str]]` | `None` | DNS servers to set. May mix IPv4 and IPv6 literals. Omit to re-enable the servers already stored on the network. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns.set_dns_mode`](/reference/domains/dns/#set_dns_mode).
