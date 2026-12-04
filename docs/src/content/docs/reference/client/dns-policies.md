---
title: "DNS policies"
description: "EeroClient methods for DNS policies (api.dns_policies): signatures, parameters, return values and side effects."
sidebar:
  order: 13
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.dns_policies`](/reference/domains/dns-policies/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`allow_cnames`](#allow_cnames) | Allow CNAME domains for the network (unverified write) | explicit or preferred |
| [`allow_cnames_for_profiles`](#allow_cnames_for_profiles) | Allow CNAME domains for profiles (unverified write) | explicit or preferred |
| [`allow_domain`](#allow_domain) | Allow a domain for the network | explicit or preferred |
| [`allow_domain_for_profiles`](#allow_domain_for_profiles) | Allow a domain for profiles (unverified write) | explicit or preferred |
| [`block_domain`](#block_domain) | Block a domain for the network (unverified write) | explicit or preferred |
| [`block_domain_for_profiles`](#block_domain_for_profiles) | Block a domain for profiles (unverified write) | explicit or preferred |
| [`get_advanced_content_filter`](#get_advanced_content_filter) | Get the advanced content filter (verified read) | explicit or preferred |
| [`get_dns_policy_applications`](#get_dns_policy_applications) | Get a profile's application policies (verified read) | explicit or preferred |
| [`get_profile_dns_policies`](#get_profile_dns_policies) | Get a profile's DNS-policy settings (verified read) | explicit or preferred |
| [`set_network_ad_block`](#set_network_ad_block) | Switch ad blocking on or off for the network or profiles | explicit or preferred |
| [`set_network_block_malware`](#set_network_block_malware) | Switch malware blocking on or off for the network | explicit or preferred |
| [`set_profile_blocked_applications`](#set_profile_blocked_applications) | Set a profile's blocked applications (unverified write) | explicit or preferred |
| [`set_profile_content_filters`](#set_profile_content_filters) | Set a profile's content-category filters | explicit or preferred |

## Reference

### allow_cnames

```python
async def allow_cnames(
    domains: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.allow_cnames` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Allow CNAME domains for the network - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.allow_cnames`](/reference/domains/dns-policies/#allow_cnames)

### allow_cnames_for_profiles

```python
async def allow_cnames_for_profiles(
    domains: List[str],
    network_id: Optional[str] = None,
    *,
    profiles: List[str],
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.allow_cnames_for_profiles` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Allow CNAME domains for profiles - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.allow_cnames_for_profiles`](/reference/domains/dns-policies/#allow_cnames_for_profiles)

### allow_domain

```python
async def allow_domain(
    domain: str,
    network_id: Optional[str] = None,
    *,
    add_cname: Optional[bool] = None,
    reason_to_allow: Optional[int] = None,
    is_delete: Optional[bool] = None,
    keep_profiles: Optional[List[str]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.allow_domain` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Allow a domain for the network - returns raw Eero API response.

Unverified write. Removal is expressed with `is_delete=True`.

**Wraps:** [`api.dns_policies.allow_domain`](/reference/domains/dns-policies/#allow_domain)

### allow_domain_for_profiles

```python
async def allow_domain_for_profiles(
    domain: str,
    network_id: Optional[str] = None,
    *,
    profiles: List[str],
    override: Optional[bool] = None,
    add_cname: Optional[bool] = None,
    reason_to_allow: Optional[int] = None,
    is_delete: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.allow_domain_for_profiles` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Allow a domain for profiles - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.allow_domain_for_profiles`](/reference/domains/dns-policies/#allow_domain_for_profiles)

### block_domain

```python
async def block_domain(
    domain: str,
    network_id: Optional[str] = None,
    *,
    is_delete: Optional[bool] = None,
    keep_profiles: Optional[List[str]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.block_domain` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Block a domain for the network - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.block_domain`](/reference/domains/dns-policies/#block_domain)

### block_domain_for_profiles

```python
async def block_domain_for_profiles(
    domain: str,
    network_id: Optional[str] = None,
    *,
    profiles: List[str],
    is_delete: Optional[bool] = None,
    override: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.block_domain_for_profiles` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Block a domain for profiles - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.block_domain_for_profiles`](/reference/domains/dns-policies/#block_domain_for_profiles)

### get_advanced_content_filter

```python
async def get_advanced_content_filter(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the advanced content filter - returns raw Eero API response (verified read).

**Wraps:** [`api.dns_policies.get_advanced_content_filter`](/reference/domains/dns-policies/#get_advanced_content_filter)

### get_dns_policy_applications

```python
async def get_dns_policy_applications(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a profile's application policies - returns raw Eero API response (verified read).

**Wraps:** [`api.dns_policies.get_profile_applications`](/reference/domains/dns-policies/#get_profile_applications)

### get_profile_dns_policies

```python
async def get_profile_dns_policies(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get a profile's DNS-policy settings - returns raw Eero API response (verified read).

**Wraps:** [`api.dns_policies.get_profile_dns_policies`](/reference/domains/dns-policies/#get_profile_dns_policies)

### set_network_ad_block

```python
async def set_network_ad_block(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    profiles: Optional[List[str]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.set_network_ad_block` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Switch ad blocking on or off for the network or profiles - returns raw Eero API response.

`profiles` REPLACES the previous profile list; an empty list with
`enabled=True` means network-wide. Entries may be ids, paths or
URLs. Omit `profiles` for the network-wide switch.

:::caution
This write has not been confirmed against a live network, and it
is a premium (Eero Plus / Eero Secure) feature
(`EeroPremiumRequiredException` otherwise). `capable: true`
under the network's `capabilities` does not mean the
DNS-policy subsystem is enabled
(`premium_dns.dns_policies_enabled`). Read `get_network` first
and only write when the stored state differs; never retry a
failed write in a loop.
:::

Invalidates the cached network, and every cached profile of the
network when `profiles` is given.

**Parameters**

- `enabled`: True to switch ad blocking on, False to switch it off
- `network_id`: ID of the network (uses preferred if None)
- `profiles`: Profiles the switch applies to, or `None` to omit
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure

**Wraps:** [`api.dns_policies.set_network_ad_block`](/reference/domains/dns-policies/#set_network_ad_block)

### set_network_block_malware

```python
async def set_network_block_malware(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.set_network_block_malware` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Switch malware blocking on or off for the network - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network, and it
is a premium (Eero Plus / Eero Secure) feature
(`EeroPremiumRequiredException` otherwise). `capable: true`
under the network's `capabilities` does not mean the
DNS-policy subsystem is enabled
(`premium_dns.dns_policies_enabled`). Read `get_network` first
and only write when the stored state differs; never retry a
failed write in a loop. The body key is validated client-side.
:::

**Parameters**

- `enabled`: True to block malware, False to stop blocking it
- `network_id`: ID of the network (uses preferred if None)
- `parent`: The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure

**Wraps:** [`api.dns_policies.set_network_block_malware`](/reference/domains/dns-policies/#set_network_block_malware)

### set_profile_blocked_applications

```python
async def set_profile_blocked_applications(
    profile_id: str,
    applications: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.set_profile_blocked_applications` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set a profile's blocked applications - returns raw Eero API response (unverified write).

**Wraps:** [`api.dns_policies.set_profile_blocked_applications`](/reference/domains/dns-policies/#set_profile_blocked_applications)

### set_profile_content_filters

```python
async def set_profile_content_filters(
    profile_id: str,
    filters: Mapping[str, bool],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.dns_policies.set_profile_content_filters` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set a profile's content-category filters - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network, and it
is a premium (Eero Plus / Eero Secure) feature. It may raise
`EeroPremiumRequiredException` if the API reports premium is
required, or it may return 200 and change nothing; read back to
confirm. Observed 2026-12-03 with
`premium_dns.dns_policies_enabled` false: the write returned 2xx
and changed nothing on read-back (it stays unverified with the
subsystem on). It applies only when
the network's DNS-policy subsystem is enabled
(`premium_dns.dns_policies_enabled`); `capable: true` under
the network's `capabilities` only means the feature is
available. With the subsystem off the API may return 200 and
change nothing. Read `get_profile_dns_policies` first, send
only the flags that differ, read back afterwards, and never retry
a failed write in a loop. The request shape follows a reported
measurement and has not been verified by the maintainer.
:::

Invalidates the cached profile, the network's profiles list and the
cached network whether or not the write succeeds, since a timeout can
follow a write the server applied. The request is never retried.

**Parameters**

- `profile_id`: The profile's bare ID, path, or absolute URL
- `filters`: Flag name -&gt; desired state, one or more of `PROFILE_CONTENT_FILTER_FLAGS`. Not mutated.
- `network_id`: ID of the network (uses preferred if None)

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroValidationException`: If `filters` is not a mapping, is empty, names an unknown flag, or has a non-bool value, or if `profile_id` or `network_id` is invalid
- `EeroPremiumRequiredException`: If the API reports that premium (Eero Plus/Secure) is required; the API may instead return 200 and change nothing, so read back to confirm

**Wraps:** [`api.dns_policies.set_profile_content_filters`](/reference/domains/dns-policies/#set_profile_content_filters)
