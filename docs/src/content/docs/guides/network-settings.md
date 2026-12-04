---
title: Network settings
description: Read and change DNS, SQM, the guest network and the security toggles of an Eero network with eero-api, using a read-compare-write pattern that avoids unnecessary mesh reboots.
---

This page covers the network-wide settings: DNS, Smart Queue Management (SQM), the guest network, and the security and IPv6 toggles. They share two properties that shape how you should automate them:

- **Several of them restart the mesh.** A DNS write reboots every eero a few minutes after it is accepted. Other settings writes may do the same.
- **A 200 response means "accepted", not "applied".** The API accepts some requests that end up changing nothing, so confirm a change by reading it back.

Every method on this page except `set_guest_network()` needs an explicit `network_id` or a preferred network: they do not auto-discover one. The examples call `get_networks()` first, which sets the preferred network.

## The safe write pattern

Use the same shape for every settings change:

1. Read the current value with `refresh_cache=True` or a non-cached read.
2. Compare it with the value you want. If it already matches, stop.
3. Write once.
4. Read back to confirm. For settings that restart the mesh, wait several minutes first.

Never call a settings write in a loop or as an automatic retry. Each accepted write can queue another restart, and a burst of them can keep the network from settling.

## DNS

:::danger[A DNS write reboots every eero]
Every DNS setter on this page restarts every eero on the network. All clients lose Wi-Fi and internet for several minutes. The call returns as soon as the request is accepted; the restart follows a few minutes later. Make DNS writes conditional, and never retry one in a loop.
:::

### Read the DNS configuration

[`get_dns_settings()`](/reference/client/dns/#get_dns_settings) returns the network resource. It is never served from the cache. The DNS settings live in two independent families:

| Field | Meaning |
|---|---|
| `data.dns.mode` | IPv4 mode: `"custom"` or `"automatic"` |
| `data.dns.custom.ips` | Stored IPv4 custom servers |
| `data.dns.parent.ips` | The upstream resolvers provided by your ISP |
| `data.dns.caching` | Whether DNS caching is on |
| `data.ipv6.name_servers.mode` | IPv6 mode: `"custom"` or `"automatic"` |
| `data.ipv6.name_servers.custom` | Stored IPv6 custom servers |

The two families are set separately, and their shapes differ: IPv4 servers sit under `custom.ips`, IPv6 servers directly under `custom`. Read every field with `.get()`.

```python title="show_dns.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        data = (await client.get_dns_settings()).get("data") or {}

        dns = data.get("dns") or {}
        print("IPv4 mode:   ", dns.get("mode"))
        print("IPv4 custom: ", (dns.get("custom") or {}).get("ips"))
        print("DNS caching: ", dns.get("caching"))

        name_servers = (data.get("ipv6") or {}).get("name_servers") or {}
        print("IPv6 mode:   ", name_servers.get("mode"))
        print("IPv6 custom: ", name_servers.get("custom"))


asyncio.run(main())
```

### Set custom DNS servers

| Method | What it writes |
|---|---|
| [`set_custom_dns_ipv4(dns_servers)`](/reference/client/dns/#set_custom_dns_ipv4) | IPv4 servers and IPv4 mode `custom`. IPv6 is left untouched |
| [`set_custom_dns_ipv6(dns_servers)`](/reference/client/dns/#set_custom_dns_ipv6) | IPv6 servers and IPv6 mode `custom`. IPv4 is left untouched |
| [`set_custom_dns(dns_servers)`](/reference/client/dns/#set_custom_dns) | A mixed list: each address goes to its own family. A family with no address in the list is left untouched |

Each family takes at most two servers, matching the two slots the Eero app offers. The SDK validates the addresses before sending anything and raises `EeroValidationException` for an invalid address, too many servers, or an empty list. An empty list is not a way to switch back to automatic: use `clear_custom_dns()` for that.

The API stores IPv6 addresses fully expanded, so `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`. Compare addresses with the `ipaddress` module, never as strings:

```python title="set_dns.py"
import asyncio
import ipaddress
from typing import Any

from eero import EeroClient

WANTED_V4 = ["1.1.1.1", "1.0.0.1"]
WANTED_V6 = ["2606:4700:4700::1111", "2606:4700:4700::1001"]


def same(current: Any, wanted: list[str]) -> bool:
    if not isinstance(current, list):
        return False
    try:
        return [ipaddress.ip_address(a) for a in current] == [ipaddress.ip_address(a) for a in wanted]
    except ValueError:
        return False


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        data = (await client.get_dns_settings()).get("data") or {}
        dns = data.get("dns") or {}
        name_servers = (data.get("ipv6") or {}).get("name_servers") or {}

        v4_ok = dns.get("mode") == "custom" and same((dns.get("custom") or {}).get("ips"), WANTED_V4)
        v6_ok = name_servers.get("mode") == "custom" and same(name_servers.get("custom"), WANTED_V6)

        if v4_ok and v6_ok:
            print("DNS already matches; nothing to do.")
            return

        # One write for both families: one mesh restart instead of two.
        await client.set_custom_dns(WANTED_V4 + WANTED_V6)
        print("Accepted. Every eero restarts in the next few minutes; check again after that.")


asyncio.run(main())
```

When both families need to change, one `set_custom_dns()` call with a mixed list sends a single write, so the mesh restarts once rather than twice.

:::caution[`set_ipv6_upstream()` is not IPv6 DNS]
[`set_ipv6_upstream()`](/reference/client/security/#set_ipv6_upstream) toggles upstream IPv6 connectivity. To set IPv6 DNS servers, use `set_custom_dns_ipv6()`.
:::

### Switch back to automatic

[`clear_custom_dns(family=None)`](/reference/client/dns/#clear_custom_dns) sets the mode back to automatic. `family` is `None` for both families, `"ipv4"` or `"ipv6"` for one.

Switching to automatic keeps the stored servers. [`set_dns_mode("custom")`](/reference/client/dns/#set_dns_mode) with no `custom_servers` turns them back on for both families. `set_dns_mode()` accepts `"auto"`, `"automatic"` or `"custom"`; any other mode raises `EeroValidationException`.

### Provider presets

There are no named DNS-provider modes. The network resource lists the providers the Eero app offers under `data.dns.default_test_servers`. To use one, pass its addresses to `set_custom_dns()`.

### DNS caching

[`set_dns_caching(enabled)`](/reference/client/dns/#set_dns_caching) turns local DNS caching on or off. It is a DNS write, so it restarts the mesh like the others. Compare it with `data.dns.caching` first.

## Smart Queue Management (SQM)

SQM reduces latency on a busy connection by managing the queue of outgoing traffic.

- [`get_sqm_settings()`](/reference/client/sqm/#get_sqm_settings) returns the network resource. The setting is `data.sqm`.
- [`set_sqm(enabled)`](/reference/client/sqm/#set_sqm) turns it on or off. This write is verified to apply, and no restart was observed when it was tested. Still read and compare first.

```python title="enable_sqm.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        current = ((await client.get_sqm_settings()).get("data") or {}).get("sqm")
        if current is True:
            print("SQM already on.")
            return

        await client.set_sqm(True)
        after = ((await client.get_sqm_settings()).get("data") or {}).get("sqm")
        print("SQM is now:", after)


asyncio.run(main())
```

## Guest network

| Method | What it does |
|---|---|
| [`get_guest_network()`](/reference/client/networks/#get_guest_network) | Read the guest network. Print `data` once to see its fields; the example below assumes `enabled` and `name`, the fields the write takes |
| [`set_guest_network(enabled, name=None)`](/reference/client/networks/#set_guest_network) | Turn it on or off, optionally renaming it. Auto-discovers a network |
| [`set_guest_password(password)`](/reference/client/networks/#set_guest_password) | Change its password |
| [`clear_guest_password()`](/reference/client/networks/#clear_guest_password) | Remove its password |

The password writes disconnect guest clients while they take effect, and turning the guest network off disconnects them too.

```python title="guest_on.py"
import asyncio

from eero import EeroClient

GUEST_NAME = "Home Guest"


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        guest = (await client.get_guest_network()).get("data") or {}
        if guest.get("enabled") and guest.get("name") == GUEST_NAME:
            print("Guest network already on.")
            return

        await client.set_guest_network(True, name=GUEST_NAME)
        print("Guest network enabled.")


asyncio.run(main())
```

## Security and IPv6 toggles

| Method | Setting |
|---|---|
| [`set_wpa3(enabled)`](/reference/client/security/#set_wpa3) | WPA3 |
| [`set_band_steering(enabled)`](/reference/client/security/#set_band_steering) | Band steering |
| [`set_upnp(enabled)`](/reference/client/security/#set_upnp) | UPnP |
| [`set_ipv6(enabled)`](/reference/client/security/#set_ipv6) | IPv6, upstream and downstream |
| [`set_ipv6_upstream(enabled)`](/reference/client/security/#set_ipv6_upstream) | Upstream (WAN-side) IPv6 only |
| [`set_mlo_mode(mode)`](/reference/client/security/#set_mlo_mode) | Multi-link operation mode |
| [`configure_security(wpa3=None, band_steering=None, upnp=None, ipv6=None)`](/reference/client/security/#configure_security) | Several of the above in one write. Only the arguments you pass are sent |

Read the current values with [`get_security_settings()`](/reference/client/security/#get_security_settings). Inspect a response from your own network to find the fields before you write comparison code.

:::caution[These writes may reboot every eero]
These toggles, except `set_mlo_mode()`, which has its own `mlo_mode` endpoint, go through the same network `settings` endpoint as DNS, and their side effects have not been confirmed. Treat each one as capable of restarting the whole mesh. Each logs a `WARNING` before it is sent. If you need to change several, use one `configure_security()` call rather than several separate writes.
:::

## DHCP and other mesh-restarting writes

:::danger[DHCP writes reboot the mesh]
[`set_dhcp()`](/reference/client/dhcp/#set_dhcp) is confirmed to restart every eero, with an outage of about eight minutes.
:::

These are also marked as possibly restarting every eero: [`set_connection_mode()`](/reference/client/dhcp/#set_connection_mode) and [`set_nat_port_randomization()`](/reference/client/dhcp/#set_nat_port_randomization) on DHCP, and [`set_secondary_wan_config()`](/reference/client/wan/#set_secondary_wan_config) and [`set_device_secondary_wan_access()`](/reference/client/wan/#set_device_secondary_wan_access) on WAN. Firmware installs through [`apply_update()`](/reference/client/updates/#apply_update) reboot every node too.

Schedule these for a maintenance window and apply the safe write pattern above.
