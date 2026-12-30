---
title: "DNS policies"
description: "EeroClient methods that read and set content filters, domain allow and block lists, blocked apps, ad blocking, and malware blocking, with signatures, parameters, return values, and side effects."
sidebar:
  order: 13
---

These are `EeroClient` methods that wrap [`api.dns_policies`](/reference/domains/dns-policies/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`allow_cnames`](#allow_cnames) | Allow CNAME domains for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_cnames_for_profiles`](#allow_cnames_for_profiles) | Allow CNAME domains for profiles. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_domain`](#allow_domain) | Allow a domain for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_domain_for_profiles`](#allow_domain_for_profiles) | Allow a domain for profiles. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`block_domain`](#block_domain) | Block a domain for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`block_domain_for_profiles`](#block_domain_for_profiles) | Block a domain for profiles. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_advanced_content_filter`](#get_advanced_content_filter) | Get the advanced content filter (verified read). |
| [`get_dns_policy_applications`](#get_dns_policy_applications) | Get a profile's application policies (verified read). |
| [`get_profile_dns_policies`](#get_profile_dns_policies) | Get a profile's DNS-policy settings (verified read). |
| [`set_network_ad_block`](#set_network_ad_block) | Switch ad blocking on or off for the network or profiles. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_block_malware`](#set_network_block_malware) | Switch malware blocking on or off for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_profile_blocked_applications`](#set_profile_blocked_applications) | Set a profile's blocked applications. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_profile_content_filters`](#set_profile_content_filters) | Set a profile's content-category filters. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> |

## Reference

### allow_cnames

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow CNAME domains for the network.

```python
async def allow_cnames(
    domains: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domains` | `List[str]` | Required | The CNAME domains to allow. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.allow_cnames`](/reference/domains/dns-policies/#allow_cnames).

### allow_cnames_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow CNAME domains for profiles.

```python
async def allow_cnames_for_profiles(
    domains: List[str],
    network_id: Optional[str] = None,
    *,
    profiles: List[str],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domains` | `List[str]` | Required | The CNAME domains to allow. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.allow_cnames_for_profiles`](/reference/domains/dns-policies/#allow_cnames_for_profiles).

### allow_domain

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow a domain for the network.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domain` | `str` | Required | The domain to allow (or, with `is_delete=True`, remove from the allow list). |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `add_cname` | `Optional[bool]` | `None` | Optional; whether to also allow the domain's CNAME chain. Omitted from the request when `None`. Keyword-only. |
| `reason_to_allow` | `Optional[int]` | `None` | Optional integer reason code. Omitted from the request when `None`. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of adding it. Omitted from the request when `None`. Keyword-only. |
| `keep_profiles` | `Optional[List[str]]` | `None` | Optional list of profile IDs/URLs whose own allow-list entries should be preserved. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Unverified write. Removal is expressed with `is_delete=True`.

Wraps [`api.dns_policies.allow_domain`](/reference/domains/dns-policies/#allow_domain).

### allow_domain_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow a domain for profiles.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domain` | `str` | Required | The domain to allow (or, with `is_delete=True`, remove). |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |
| `override` | `Optional[bool]` | `None` | Optional; whether this entry overrides a conflicting network-wide entry. Omitted from the request when `None`. Keyword-only. |
| `add_cname` | `Optional[bool]` | `None` | Optional; whether to also allow the domain's CNAME chain. Omitted from the request when `None`. Keyword-only. |
| `reason_to_allow` | `Optional[int]` | `None` | Optional integer reason code. Omitted from the request when `None`. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of adding it. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.allow_domain_for_profiles`](/reference/domains/dns-policies/#allow_domain_for_profiles).

### block_domain

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Block a domain for the network.

```python
async def block_domain(
    domain: str,
    network_id: Optional[str] = None,
    *,
    is_delete: Optional[bool] = None,
    keep_profiles: Optional[List[str]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domain` | `str` | Required | The domain to block (or, with `is_delete=True`, remove from the block list). |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of blocking it. Omitted from the request when `None`. Keyword-only. |
| `keep_profiles` | `Optional[List[str]]` | `None` | Optional list of profile IDs/URLs whose own block-list entries should be preserved. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.block_domain`](/reference/domains/dns-policies/#block_domain).

### block_domain_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Block a domain for profiles.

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

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `domain` | `str` | Required | The domain to block (or, with `is_delete=True`, remove). |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of blocking it. Omitted from the request when `None`. Keyword-only. |
| `override` | `Optional[bool]` | `None` | Optional; whether this entry overrides a conflicting network-wide entry. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.block_domain_for_profiles`](/reference/domains/dns-policies/#block_domain_for_profiles).

### get_advanced_content_filter

Get the advanced content filter (verified read).

```python
async def get_advanced_content_filter(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.get_advanced_content_filter`](/reference/domains/dns-policies/#get_advanced_content_filter).

### get_dns_policy_applications

Get a profile's application policies (verified read).

```python
async def get_dns_policy_applications(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.get_profile_applications`](/reference/domains/dns-policies/#get_profile_applications).

### get_profile_dns_policies

Get a profile's DNS-policy settings (verified read).

```python
async def get_profile_dns_policies(
    profile_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.get_profile_dns_policies`](/reference/domains/dns-policies/#get_profile_dns_policies).

### set_network_ad_block

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch ad blocking on or off for the network or profiles.

```python
async def set_network_ad_block(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    profiles: Optional[List[str]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to switch ad blocking on, False to switch it off. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `profiles` | `Optional[List[str]]` | `None` | Profiles the switch applies to, or `None` to omit. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure

`profiles` REPLACES the previous profile list; an empty list with `enabled=True` means network-wide. Entries may be ids, paths or URLs. Omit `profiles` for the network-wide switch.

**Warning:** This write has not been confirmed against a live network, and it is a premium (Eero Plus / Eero Secure) feature (`EeroPremiumRequiredException` otherwise). `capable: true` under the network's `capabilities` does not mean the DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled`). Read `get_network` first and only write when the stored state differs; never retry a failed write in a loop.

Invalidates the cached network, and every cached profile of the network when `profiles` is given.

Wraps [`api.dns_policies.set_network_ad_block`](/reference/domains/dns-policies/#set_network_ad_block).

### set_network_block_malware

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch malware blocking on or off for the network.

```python
async def set_network_block_malware(
    enabled: bool,
    network_id: Optional[str] = None,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to block malware, False to stop blocking it. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own envelope. When omitted, the cached network envelope is used if one is fresh. Read only. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure

**Warning:** This write has not been confirmed against a live network, and it is a premium (Eero Plus / Eero Secure) feature (`EeroPremiumRequiredException` otherwise). `capable: true` under the network's `capabilities` does not mean the DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled`). Read `get_network` first and only write when the stored state differs; never retry a failed write in a loop. The body key is validated client-side.

Wraps [`api.dns_policies.set_network_block_malware`](/reference/domains/dns-policies/#set_network_block_malware).

### set_profile_blocked_applications

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set a profile's blocked applications.

```python
async def set_profile_blocked_applications(
    profile_id: str,
    applications: List[str],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `applications` | `List[str]` | Required | The application identifiers to block. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.dns_policies.set_profile_blocked_applications`](/reference/domains/dns-policies/#set_profile_blocked_applications).

### set_profile_content_filters

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span>

Set a profile's content-category filters.

```python
async def set_profile_content_filters(
    profile_id: str,
    filters: Mapping[str, bool],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `filters` | `Mapping[str, bool]` | Required | Flag name -&gt; desired state, one or more of `PROFILE_CONTENT_FILTER_FLAGS`. Not mutated. |
| `network_id` | `Optional[str]` | `None` | ID of the network (uses preferred if None). |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroException`: If no network ID is available
- `EeroValidationException`: If `filters` is not a mapping, is empty, names an unknown flag, or has a non-bool value, or if `profile_id` or `network_id` is invalid
- `EeroPremiumRequiredException`: If the API reports that premium (Eero Plus/Secure) is required; the API may instead return 200 and change nothing, so read back to confirm

**Note:** Live-verified 2026-12-30 by read-back on one network with Eero Plus active and `premium_dns.dns_policies_enabled` true: each of the ten flags was switched on and off, one at a time, every read-back matched, and no other flag changed. No restart was seen in that test (the first write was watched for nine minutes), which isn't a guarantee for other networks. Actual blocking was confirmed only for `block_streaming_content`: on a phone, YouTube and Netflix were blocked while it was on, and YouTube worked again after it was off. For the other nine flags, only the stored values were confirmed.

**Warning:** A 200 alone proves nothing. This is a premium (Eero Plus / Eero Secure) feature and applies only when the network's DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled` on `get_network`). Observed 2026-12-03 with `dns_policies_enabled` false: the write returned 2xx and the read-back was unchanged. `capabilities.<name>.capable` (for example `capabilities.unified_content_filters.capable` or `capabilities.premium.capable`) only means the feature is available, not that it is on, and is not the same as `premium_dns.dns_policies_enabled`. Read `get_profile_dns_policies` first, compare against `data.unified_content_filters.dns_policies`, send only the flags that differ, and read back afterwards. Never retry a failed write in a loop.

Invalidates the cached profile, the network's profiles list and the cached network whether or not the write succeeds, since a timeout can follow a write the server applied. The request is never retried.

Wraps [`api.dns_policies.set_profile_content_filters`](/reference/domains/dns-policies/#set_profile_content_filters).
