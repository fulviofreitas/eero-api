---
title: "dns_policies — DnsPoliciesAPI"
description: "DnsPoliciesAPI (api.dns_policies) methods that read and set content filters, domain allow and block lists, blocked apps, ad blocking, and malware blocking, with signatures, parameters, return values, and side effects."
sidebar:
  label: "dns_policies"
  order: 13
---

Access `DnsPoliciesAPI` as `api.dns_policies` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/dns-policies/).

## Methods

| Method | Description |
|---|---|
| [`allow_cnames`](#allow_cnames) | Allow a list of CNAME domains network-wide. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_cnames_for_profiles`](#allow_cnames_for_profiles) | Allow a list of CNAME domains for one or more profiles. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_domain`](#allow_domain) | Add (or remove) a domain from the network-wide allow list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`allow_domain_for_profiles`](#allow_domain_for_profiles) | Add (or remove) a domain from one or more profiles' allow lists. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`block_domain`](#block_domain) | Add (or remove) a domain from the network-wide block list. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`block_domain_for_profiles`](#block_domain_for_profiles) | Add (or remove) a domain from one or more profiles' block lists. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_advanced_content_filter`](#get_advanced_content_filter) | Get the network's advanced content filter allow/block lists. |
| [`get_profile_applications`](#get_profile_applications) | Get the applications a profile can block, and which are blocked. |
| [`get_profile_dns_policies`](#get_profile_dns_policies) | Get a profile's complete DNS-policy settings. |
| [`set_network_ad_block`](#set_network_ad_block) | Switch ad blocking on or off, network-wide or per profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_network_block_malware`](#set_network_block_malware) | Switch malware blocking on or off for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_profile_blocked_applications`](#set_profile_blocked_applications) | Set the applications blocked for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_profile_content_filters`](#set_profile_content_filters) | Set content-category filters for a profile. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### allow_cnames

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow a list of CNAME domains network-wide.

```python
async def allow_cnames(
    network_id: str,
    domains: List[str],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domains` | `List[str]` | Required | The CNAME domains to allow. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body (`{"domains": [...]}`) to the network's `dns_policies/network/allowed/cnames` resource. This endpoint declares only the `domains` field — no `is_delete` or `keep_profiles`.

Called by [`EeroClient.allow_cnames`](/reference/client/dns-policies/#allow_cnames).

### allow_cnames_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Allow a list of CNAME domains for one or more profiles.

```python
async def allow_cnames_for_profiles(
    network_id: str,
    domains: List[str],
    *,
    profiles: List[str],
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domains` | `List[str]` | Required | The CNAME domains to allow. |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body (`{"domains": [...], "profiles": [...]}`) to the network's `dns_policies/profiles/allowed/cnames` resource. This endpoint declares only `domains` and `profiles`.

Called by [`EeroClient.allow_cnames_for_profiles`](/reference/client/dns-policies/#allow_cnames_for_profiles).

### allow_domain

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add (or remove) a domain from the network-wide allow list.

```python
async def allow_domain(
    network_id: str,
    domain: str,
    *,
    add_cname: Optional[bool] = None,
    reason_to_allow: Optional[int] = None,
    is_delete: Optional[bool] = None,
    keep_profiles: Optional[List[str]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domain` | `str` | Required | The domain to allow (or, with `is_delete=True`, remove from the allow list). |
| `add_cname` | `Optional[bool]` | `None` | Optional; whether to also allow the domain's CNAME chain. Omitted from the request when `None`. Keyword-only. |
| `reason_to_allow` | `Optional[int]` | `None` | Optional integer reason code. Omitted from the request when `None`. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of adding it. Omitted from the request when `None`. Keyword-only. |
| `keep_profiles` | `Optional[List[str]]` | `None` | Optional list of profile IDs/URLs whose own allow-list entries should be preserved. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"cnames": [...], "profile_list": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body to the network's `dns_policies/network/allowed` resource. Only `domain` plus whichever optional fields are supplied are sent; unsupplied optional fields are omitted from the request entirely. Set `is_delete=True` to remove the domain — the API expresses removal on this endpoint through this field, not a DELETE verb.

Called by [`EeroClient.allow_domain`](/reference/client/dns-policies/#allow_domain).

### allow_domain_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add (or remove) a domain from one or more profiles' allow lists.

```python
async def allow_domain_for_profiles(
    network_id: str,
    domain: str,
    *,
    profiles: List[str],
    override: Optional[bool] = None,
    add_cname: Optional[bool] = None,
    reason_to_allow: Optional[int] = None,
    is_delete: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domain` | `str` | Required | The domain to allow (or, with `is_delete=True`, remove). |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |
| `override` | `Optional[bool]` | `None` | Optional; whether this entry overrides a conflicting network-wide entry. Omitted from the request when `None`. Keyword-only. |
| `add_cname` | `Optional[bool]` | `None` | Optional; whether to also allow the domain's CNAME chain. Omitted from the request when `None`. Keyword-only. |
| `reason_to_allow` | `Optional[int]` | `None` | Optional integer reason code. Omitted from the request when `None`. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of adding it. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"cnames": [...], "profile_list": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body to the network's `dns_policies/profiles/allowed` resource. `domain` and `profiles` are always sent; the remaining fields are sent only when supplied. Set `is_delete=True` to remove the domain instead of adding it — there is no DELETE verb for this resource.

Called by [`EeroClient.allow_domain_for_profiles`](/reference/client/dns-policies/#allow_domain_for_profiles).

### block_domain

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add (or remove) a domain from the network-wide block list.

```python
async def block_domain(
    network_id: str,
    domain: str,
    *,
    is_delete: Optional[bool] = None,
    keep_profiles: Optional[List[str]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domain` | `str` | Required | The domain to block (or, with `is_delete=True`, remove from the block list). |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of blocking it. Omitted from the request when `None`. Keyword-only. |
| `keep_profiles` | `Optional[List[str]]` | `None` | Optional list of profile IDs/URLs whose own block-list entries should be preserved. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body to the network's `dns_policies/network/blocked` resource. Only `domain` plus whichever optional fields are supplied are sent. Set `is_delete=True` to remove the domain from the block list instead of adding it — there is no DELETE verb for this resource.

Called by [`EeroClient.block_domain`](/reference/client/dns-policies/#block_domain).

### block_domain_for_profiles

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Add (or remove) a domain from one or more profiles' block lists.

```python
async def block_domain_for_profiles(
    network_id: str,
    domain: str,
    *,
    profiles: List[str],
    is_delete: Optional[bool] = None,
    override: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `domain` | `str` | Required | The domain to block (or, with `is_delete=True`, remove). |
| `profiles` | `List[str]` | Required | The profile IDs/URLs the write applies to. Keyword-only. |
| `is_delete` | `Optional[bool]` | `None` | Optional; `True` removes the domain instead of blocking it. Omitted from the request when `None`. Keyword-only. |
| `override` | `Optional[bool]` | `None` | Optional; whether this entry overrides a conflicting network-wide entry. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body to the network's `dns_policies/profiles/blocked` resource. `domain` and `profiles` are always sent; `is_delete` and `override` are sent only when supplied. Set `is_delete=True` to remove the domain instead of blocking it — there is no DELETE verb for this resource.

Called by [`EeroClient.block_domain_for_profiles`](/reference/client/dns-policies/#block_domain_for_profiles).

### get_advanced_content_filter

Get the network's advanced content filter allow/block lists.

```python
async def get_advanced_content_filter(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `advanced_content_filter` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"allowed_list": [...], "blocked_list": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure
- `EeroAPIException`: If the API returns an error

GETs the network's `advanced_content_filter` link. Live-verified.

Called by [`EeroClient.get_advanced_content_filter`](/reference/client/dns-policies/#get_advanced_content_filter).

### get_profile_applications

Get the applications a profile can block, and which are blocked.

```python
async def get_profile_applications(
    network_id: str,
    profile_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the profile belongs to. |
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"applications": [...], "categories_list": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs `networks/{id}/dns_policies/profiles/{profile}/applications`. Live-verified.

Called by [`EeroClient.get_dns_policy_applications`](/reference/client/dns-policies/#get_dns_policy_applications).

### get_profile_dns_policies

Get a profile's complete DNS-policy settings.

```python
async def get_profile_dns_policies(
    network_id: str,
    profile_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the profile belongs to. |
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"dns_policies": {...}, "unified_content_filters": {"is_content_filters_set": bool, "dns_policies": {...}}, "advanced_content_filters": {...}, "ad_block_settings": {...}, "blocked_applications": [...], ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `profile_id` is not a valid profile reference
- `EeroAPIException`: If the API returns an error

GETs `networks/{id}/dns_policies/profiles/{profile}`. Live-verified on 2026-12-01 on one network without Eero Plus (200, one empty profile). The response carries both generations of the content-category flags: the legacy four under `data.dns_policies` and the ten unified flags under `data.unified_content_filters.dns_policies`, plus the profile's advanced allow/block lists, ad-block settings and blocked applications. This is the read-back for `set_profile_content_filters`.

Called by [`EeroClient.get_profile_dns_policies`](/reference/client/dns-policies/#get_profile_dns_policies).

### set_network_ad_block

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch ad blocking on or off, network-wide or per profile.

```python
async def set_network_ad_block(
    network_id: str,
    enabled: bool,
    *,
    profiles: Optional[List[str]] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to switch ad blocking on, False to switch it off. |
| `profiles` | `Optional[List[str]]` | `None` | Optional profile references the switch applies to, each a bare id, an API-returned path, or an absolute URL; they are sent as `/2.2/networks/{network}/profiles/{profile}` paths. Replaces the previous list. Omitted from the request when `None`; an empty list is sent as `[]`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its own `url` is used as the base instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If a profile reference is not valid for this network
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure
- `EeroAPIException`: If the API returns an error

POSTs a JSON body to the network's `dns_policies/adblock` resource: `{"enable": enabled}`, plus `"profiles"` when `profiles` is supplied. The `profiles` list REPLACES the previous list; an empty list with `enabled=True` means network-wide. Omit `profiles` for the network-wide switch.

This path is a literal sub-path of the network URL that no envelope publishes as a link; the SDK exposes it because a downstream integration has used it for years.

**Warning:** This write has not been confirmed against a live network, and it is a premium (Eero Plus / Eero Secure) feature. `capable: true` under the network's `capabilities` does not mean the DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled`). Follow the read-compare-skip discipline: read `get_network` (`premium_dns`) first, and only issue this write when the stored state differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_network_ad_block`](/reference/client/dns-policies/#set_network_ad_block).

### set_network_block_malware

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Switch malware blocking on or off for the network.

```python
async def set_network_block_malware(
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
| `enabled` | `bool` | Required | True to block malware, False to stop blocking it. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its own `url` is used as the base instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroPremiumRequiredException`: If the network is not on Eero Plus/Secure
- `EeroAPIException`: If the API returns an error

POSTs `{"block_malware": enabled}` to the network's `dns_policies/network` resource.

This path is a literal sub-path of the network URL that no envelope publishes as a link; the SDK exposes it because a downstream integration has used it for years.

**Warning:** This write has not been confirmed against a live network, and it is a premium (Eero Plus / Eero Secure) feature. `capable: true` under the network's `capabilities` does not mean the DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled`). Follow the read-compare-skip discipline: read `get_network` (`premium_dns`) first, and only issue this write when the stored state differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_network_block_malware`](/reference/client/dns-policies/#set_network_block_malware).

### set_profile_blocked_applications

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the applications blocked for a profile.

```python
async def set_profile_blocked_applications(
    network_id: str,
    profile_id: str,
    applications: List[str],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the profile belongs to. |
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `applications` | `List[str]` | Required | The application identifiers to block. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body (`{"applications": [...]}`) to `networks/{id}/dns_policies/profiles/{profile}/applications/blocked`. This replaces the full blocked-applications list for the profile.

Called by [`EeroClient.set_profile_blocked_applications`](/reference/client/dns-policies/#set_profile_blocked_applications).

### set_profile_content_filters

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set content-category filters for a profile.

```python
async def set_profile_content_filters(
    network_id: str,
    profile_id: str,
    filters: Mapping[str, bool],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the profile belongs to. |
| `profile_id` | `str` | Required | The profile's bare ID, path, or absolute URL. |
| `filters` | `Mapping[str, bool]` | Required | Flag name -&gt; desired state, one or more of `PROFILE_CONTENT_FILTER_FLAGS`. Not mutated. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroValidationException`: If `filters` is not a mapping, is empty, names an unknown flag, or has a non-bool value, or if `profile_id` or `network_id` is invalid
- `EeroAuthenticationException`: If not authenticated
- `EeroPremiumRequiredException`: If the API reports that premium (Eero Plus/Secure) is required; the API may instead return 200 and change nothing, so read back to confirm
- `EeroAPIException`: If the API returns an error

POSTs a flat JSON object of booleans (for example `{"block_gaming_content": true}`) to `networks/{id}/dns_policies/profiles/{profile}`. Only the supplied flags are sent; the others are assumed to be left as they are. Keys must be in `PROFILE_CONTENT_FILTER_FLAGS` and values must be `bool`: the API discards unknown keys with a 200, so both are checked client-side before any request.

This path is a literal sub-path of the network URL that no envelope publishes as a link.

**Warning:** This write has not been confirmed against a live network: the request shape follows a reported measurement and has not been verified by the maintainer. It is a premium (Eero Plus / Eero Secure) feature and applies only when the network's DNS-policy subsystem is enabled (`premium_dns.dns_policies_enabled` on `get_network`). `capabilities.<name>.capable` (for example `capabilities.unified_content_filters.capable` or `capabilities.premium.capable`) only means the feature is available, not that it is on, and is not the same as `premium_dns.dns_policies_enabled`. With the subsystem off the API may refuse the write or return 200 and change nothing, so a 200 proves nothing. Observed 2026-12-03 with `dns_policies_enabled` false: the write returned 2xx and the read-back was unchanged. It stays unverified with the subsystem on. Whether this write restarts any node has not been characterized; DNS writes on this API restart the mesh. Read `get_profile_dns_policies` first, compare against `data.unified_content_filters.dns_policies`, send only the flags that differ, read back afterwards, and never retry a failed write in a loop.

Called by [`EeroClient.set_profile_content_filters`](/reference/client/dns-policies/#set_profile_content_filters).
