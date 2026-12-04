---
title: "subnets — SubnetsAPI"
description: "Subnet configuration and per-subnet content-filter API for Eero: the 5 public members of SubnetsAPI (api.subnets)."
sidebar:
  label: "subnets"
  order: 31
---

`SubnetsAPI` is reached as `api.subnets` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `SubnetsAPI` |
| Module | `eero.api.subnets` |
| Access | `api.subnets` |

## Class docstring

Subnet configuration and per-subnet content-filter API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`delete_subnet`](#delete_subnet) | async | Delete a subnet's configuration |
| [`get_config`](#get_config) | async | Get the network's subnets configuration |
| [`get_content_filters`](#get_content_filters) | async | Get content filters for a subnet |
| [`set_config`](#set_config) | async | Create or edit a subnet configuration |
| [`set_content_filters`](#set_content_filters) | async | Set content filters for one or more subnets |

## Reference

### delete_subnet

```python
async def delete_subnet(network_id: str, subnet_type: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Delete a subnet's configuration - returns raw Eero API response.

Issues a DELETE to the network's `subnets_config/{subnet_type}`
sub-resource.

:::caution
This write has not been confirmed against a live network. Never
retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `subnet_type`: The subnet type to delete, as returned in `get_config`'s `subnet_type` field.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_subnet`](/reference/client/subnets/#delete_subnet)

### get_config

```python
async def get_config(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's subnets configuration - returns raw Eero API response.

GETs the network's `subnets_config` sub-resource. This is a
verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `subnets_config` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_subnets_config`](/reference/client/subnets/#get_subnets_config)

### get_content_filters

```python
async def get_content_filters(network_id: str, subnet_id: str) -> Dict[str, Any]: ...
```

Get content filters for a subnet - returns raw Eero API response.

GETs the network's
`subnets_config/{subnet_id}/dns_policies/content_filters`
sub-resource. This is a verified read.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `subnet_id`: The subnet's bare ID, as returned in `get_config`'s `subnet_id` field.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_subnet_content_filters`](/reference/client/subnets/#get_subnet_content_filters)

### set_config

```python
async def set_config(network_id: str, config: Mapping[str, Any]) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Create or edit a subnet configuration - returns raw Eero API response.

Issues a JSON PUT to the network's `subnets_config` sub-resource
with `config` forwarded unchanged. See the module docstring for
the declared `SubnetConfig` field names; this method performs no
validation of `config`'s keys or values. The `password` value,
when present, is never logged.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_config` first, and
only issue this write when the stored configuration differs
from the desired one. Never retry a failed write in a loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `config`: The subnet configuration, forwarded to the API unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_subnets_config`](/reference/client/subnets/#set_subnets_config)

### set_content_filters

```python
async def set_content_filters(
    network_id: str,
    filters: Mapping[str, Any],
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set content filters for one or more subnets - returns raw Eero API response.

Issues a JSON PUT to the network's
`subnets_config/dns_policies/content_filters` sub-resource. The
API declares `content_filters` and `subnets` as the fields for
this endpoint; `filters` is forwarded to the API unchanged, with
no validation of its keys or values.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_content_filters`
first, and only issue this write when the stored configuration
differs from the desired one. Never retry a failed write in a
loop.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `filters`: The content-filters payload, forwarded to the API unchanged.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_subnet_content_filters`](/reference/client/subnets/#set_subnet_content_filters)
