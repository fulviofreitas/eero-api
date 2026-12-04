---
title: "subnets — SubnetsAPI"
description: "SubnetsAPI (api.subnets) methods that read, set, and delete subnet configuration and per-subnet content filters, with signatures, parameters, return values, and side effects."
sidebar:
  label: "subnets"
  order: 31
---

Access `SubnetsAPI` as `api.subnets` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/subnets/).

## Methods

| Method | Description |
|---|---|
| [`delete_subnet`](#delete_subnet) | Delete a subnet's configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_config`](#get_config) | Get the network's subnets configuration. |
| [`get_content_filters`](#get_content_filters) | Get content filters for a subnet. |
| [`set_config`](#set_config) | Create or edit a subnet configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_content_filters`](#set_content_filters) | Set content filters for one or more subnets. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### delete_subnet

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a subnet's configuration.

```python
async def delete_subnet(
    network_id: str,
    subnet_type: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `subnet_type` | `str` | Required | The subnet type to delete, as returned in `get_config`'s `subnet_type` field. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a DELETE to the network's `subnets_config/{subnet_type}` sub-resource.

Called by [`EeroClient.delete_subnet`](/reference/client/subnets/#delete_subnet).

### get_config

Get the network's subnets configuration.

```python
async def get_config(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `subnets_config` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `subnets_config` sub-resource. This is a verified read.

Called by [`EeroClient.get_subnets_config`](/reference/client/subnets/#get_subnets_config).

### get_content_filters

Get content filters for a subnet.

```python
async def get_content_filters(
    network_id: str,
    subnet_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `subnet_id` | `str` | Required | The subnet's bare ID, as returned in `get_config`'s `subnet_id` field. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `subnets_config/{subnet_id}/dns_policies/content_filters` sub-resource. This is a verified read.

Called by [`EeroClient.get_subnet_content_filters`](/reference/client/subnets/#get_subnet_content_filters).

### set_config

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--may-reboot" title="Side effects not characterized; may restart every eero">may restart mesh</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create or edit a subnet configuration.

```python
async def set_config(
    network_id: str,
    config: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `config` | `Mapping[str, Any]` | Required | The subnet configuration, forwarded to the API unchanged. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `subnets_config` sub-resource with `config` forwarded unchanged. See the module docstring for the declared `SubnetConfig` field names; this method performs no validation of `config`'s keys or values. The `password` value, when present, is never logged.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_config` first, and only issue this write when the stored configuration differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_subnets_config`](/reference/client/subnets/#set_subnets_config).

### set_content_filters

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set content filters for one or more subnets.

```python
async def set_content_filters(
    network_id: str,
    filters: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `filters` | `Mapping[str, Any]` | Required | The content-filters payload, forwarded to the API unchanged. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the network's `subnets_config/dns_policies/content_filters` sub-resource. The API declares `content_filters` and `subnets` as the fields for this endpoint; `filters` is forwarded to the API unchanged, with no validation of its keys or values.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_content_filters` first, and only issue this write when the stored configuration differs from the desired one. Never retry a failed write in a loop.

Called by [`EeroClient.set_subnet_content_filters`](/reference/client/subnets/#set_subnet_content_filters).
