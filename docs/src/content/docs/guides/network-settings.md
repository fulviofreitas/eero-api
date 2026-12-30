---
title: Network settings
description: Read and change the DNS, SQM, guest network, security, IPv6, and DHCP settings of an Eero network with eero-api, using a read-compare-write pattern that avoids unnecessary mesh restarts.
---

Read and change the network-wide settings of an Eero network: DNS, Smart Queue Management (SQM), the guest network, security and IPv6 toggles, and DHCP. Use the read-compare-write pattern on this page so that you restart your network only when a value really changes.

An Eero network is a _mesh_: several access points, called _eeros_, that work together as one Wi-Fi network. Two facts shape how you automate the settings on this page:

- **Some writes restart the mesh.** A DNS write or a DHCP write restarts every eero a few minutes after the API accepts it. A multi-link operation (MLO) mode write also restarts every eero, and in testing the restart began within seconds. Other settings writes might do the same.
- **HTTP 200 means accepted, not applied.** The API accepts some requests that change nothing, so confirm each change by reading it back.

Before you begin, set a network. Every method on this page except `set_guest_network()` needs an explicit `network_id` or a preferred network; they don't discover a network automatically. The examples call `get_networks()` first, which sets the preferred network.

## The safe write pattern

Use these steps for every settings change:

1. Read the current value. Use `refresh_cache=True` or a method that is never cached.
2. Compare the current value with the value you want. If they match, stop.
3. Write once.
4. Read the value back to confirm the change. For a setting that restarts the mesh, wait several minutes before you read.

Never call a settings write in a loop or as an automatic retry. Each accepted write can queue another restart, and a series of restarts can keep the network from recovering.

## DNS

:::danger[A DNS write restarts every eero]
Every DNS setter on this page restarts every eero on the network, and all devices lose Wi-Fi and internet access for several minutes. The call returns as soon as the API accepts the request; the restart follows a few minutes later. Write DNS settings only when they differ from the current values, and never retry a DNS write in a loop.
:::

### Read the DNS configuration

[`get_dns_settings()`](/reference/client/dns/#get_dns_settings) returns the network resource. The client never serves it from the cache. The DNS settings are in two independent families, IPv4 and IPv6:

- `data.dns.mode`: the IPv4 mode, `"custom"` or `"automatic"`.
- `data.dns.custom.ips`: the stored IPv4 custom servers.
- `data.dns.parent.ips`: the upstream resolvers that your ISP provides.
- `data.dns.caching`: whether DNS caching is on.
- `data.ipv6.name_servers.mode`: the IPv6 mode, `"custom"` or `"automatic"`.
- `data.ipv6.name_servers.custom`: the stored IPv6 custom servers.

You set the two families separately, and their shapes differ: IPv4 servers are under `custom.ips`, but IPv6 servers are directly under `custom`. Read every field with `.get()`.

```python title="show_dns.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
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

- [`set_custom_dns_ipv4(dns_servers)`](/reference/client/dns/#set_custom_dns_ipv4) writes IPv4 servers and sets the IPv4 mode to `custom`. It leaves IPv6 unchanged.
- [`set_custom_dns_ipv6(dns_servers)`](/reference/client/dns/#set_custom_dns_ipv6) writes IPv6 servers and sets the IPv6 mode to `custom`. It leaves IPv4 unchanged.
- [`set_custom_dns(dns_servers)`](/reference/client/dns/#set_custom_dns) takes a mixed list and sends each address to its own family. It leaves a family unchanged if the list has no address for it.

Each family takes at most two servers, which matches the two slots that the Eero app offers. The SDK validates the addresses before it sends anything. It raises `EeroValidationException` for an invalid address, too many servers, or an empty list. An empty list doesn't switch the mode back to automatic; use `clear_custom_dns()` for that.

The API stores IPv6 addresses fully expanded, so `2606:4700:4700::1111` reads back as `2606:4700:4700:0:0:0:0:1111`. Compare addresses with the `ipaddress` module, never as strings.

When both families need to change, one `set_custom_dns()` call with a mixed list sends a single write, so the mesh restarts once instead of twice. The following example does that, and only when the current servers differ:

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
        await client.get_networks()  # sets the preferred network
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

To set IPv6 DNS servers, use `set_custom_dns_ipv6()`. [`set_ipv6_upstream()`](/reference/client/security/#set_ipv6_upstream) doesn't set DNS; it turns upstream IPv6 connectivity on or off.

### Switch back to automatic DNS

[`clear_custom_dns(family=None)`](/reference/client/dns/#clear_custom_dns) sets the mode back to automatic. Set `family` to `None` for both families, or to `"ipv4"` or `"ipv6"` for one family.

Switching to automatic keeps the stored servers. To turn them back on for both families, call [`set_dns_mode("custom")`](/reference/client/dns/#set_dns_mode) with no `custom_servers`. `set_dns_mode()` accepts `"auto"`, `"automatic"`, or `"custom"`. Any other mode raises `EeroValidationException`.

### Use a DNS provider

There are no named DNS-provider modes. The network resource lists the providers that the Eero app offers in `data.dns.default_test_servers`. To use one, pass its addresses to `set_custom_dns()`.

### Turn DNS caching on or off

[`set_dns_caching(enabled)`](/reference/client/dns/#set_dns_caching) turns local DNS caching on or off. It is a DNS write, so it restarts the mesh like the other DNS writes. Compare the value with `data.dns.caching` first.

## Smart Queue Management (SQM)

SQM reduces latency on a busy internet connection by managing the queue of outgoing traffic.

- [`get_sqm_settings()`](/reference/client/sqm/#get_sqm_settings) returns the network resource. The setting is in `data.sqm`.
- [`set_sqm(enabled)`](/reference/client/sqm/#set_sqm) turns SQM on or off. This write is verified to apply, and no restart was observed when it was tested. Still read and compare first.

```python title="enable_sqm.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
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

- [`get_guest_network()`](/reference/client/networks/#get_guest_network) reads the guest network. Print `data` once to see its fields. The following example assumes `enabled` and `name`, which are the fields that the write takes.
- [`set_guest_network(enabled, name=None)`](/reference/client/networks/#set_guest_network) turns the guest network on or off, and optionally renames it. It discovers a network automatically.
- [`set_guest_password(password)`](/reference/client/networks/#set_guest_password) changes the guest password.
- [`clear_guest_password()`](/reference/client/networks/#clear_guest_password) removes the guest password.

Changing or removing the guest password disconnects guest devices while the change takes effect. Turning off the guest network also disconnects them.

```python title="guest_on.py"
import asyncio

from eero import EeroClient

GUEST_NAME = "Home Guest"


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        guest = (await client.get_guest_network()).get("data") or {}
        if guest.get("enabled") and guest.get("name") == GUEST_NAME:
            print("Guest network already on.")
            return

        await client.set_guest_network(True, name=GUEST_NAME)
        print("Guest network enabled.")


asyncio.run(main())
```

## Security and IPv6 toggles

- [`set_wpa3(enabled)`](/reference/client/security/#set_wpa3) turns WPA3 on or off.
- [`set_band_steering(enabled)`](/reference/client/security/#set_band_steering) turns band steering on or off.
- [`set_upnp(enabled)`](/reference/client/security/#set_upnp) turns UPnP on or off.
- [`set_ipv6(enabled)`](/reference/client/security/#set_ipv6) turns IPv6 on or off, both upstream and downstream.
- [`set_ipv6_upstream(enabled)`](/reference/client/security/#set_ipv6_upstream) turns only upstream (WAN-side) IPv6 on or off.
- [`set_mlo_mode(mode)`](/reference/client/security/#set_mlo_mode) sets the multi-link operation (MLO) mode.
- [`configure_security(wpa3=None, band_steering=None, upnp=None, ipv6=None)`](/reference/client/security/#configure_security) changes several of these settings in one write. It sends only the arguments that you pass.

To read the current values, call [`get_security_settings()`](/reference/client/security/#get_security_settings). Inspect a response from your own network to find the fields before you write comparison code.

:::danger[An MLO mode write restarts every eero]
`set_mlo_mode()` is confirmed to restart every eero. In a test on one network on 2026-12-30, each write restarted all four eeros and internet access was down for about one minute. Write the mode only when it differs from the current value, and never retry the write in a loop.
:::

:::caution[The other toggles might restart every eero]
Except for `set_mlo_mode()`, these toggles use the same network `settings` endpoint as DNS, and their side effects aren't confirmed. Treat each one as able to restart the whole mesh. Each logs a `WARNING` before the SDK sends it. To change several settings, use one `configure_security()` call instead of several separate writes.
:::

## DHCP and other mesh-restarting writes

The Dynamic Host Configuration Protocol (DHCP) settings control how the network assigns IP addresses to devices.

:::danger[DHCP writes restart the mesh]
[`set_dhcp()`](/reference/client/dhcp/#set_dhcp) is confirmed to restart every eero, with an outage of about eight minutes.
:::

The following writes are also marked as possibly restarting every eero:

- [`set_connection_mode()`](/reference/client/dhcp/#set_connection_mode) and [`set_nat_port_randomization()`](/reference/client/dhcp/#set_nat_port_randomization) in the DHCP group.
- [`set_secondary_wan_config()`](/reference/client/wan/#set_secondary_wan_config) and [`set_device_secondary_wan_access()`](/reference/client/wan/#set_device_secondary_wan_access) in the WAN group.

Firmware installs through [`apply_update()`](/reference/client/updates/#apply_update) also reboot every eero.

Schedule these writes for a maintenance window, and follow [the safe write pattern](#the-safe-write-pattern).

## Related

- [Error handling](/guides/error-handling/#never-retry-writes): what to do when a write fails.
- [Networks](/guides/networks/#change-network-wide-values): rename the network, change its password, or reboot it.
- [Troubleshooting](/troubleshooting/#dns): fixes for DNS problems.
