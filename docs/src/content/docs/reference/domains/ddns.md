---
title: "ddns — DdnsAPI"
description: "DdnsAPI (api.ddns) methods that enable or disable dynamic DNS on a network, with signatures, parameters, return values, and side effects."
sidebar:
  label: "ddns"
  order: 8
---

Access `DdnsAPI` as `api.ddns` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/ddns/).

## Methods

| Method | Description |
|---|---|
| [`disable`](#disable) | Disable dynamic DNS for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`enable`](#enable) | Enable dynamic DNS for a network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### disable

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Disable dynamic DNS for a network.

```python
async def disable(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `ddns/disable` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a PUT with no request body to the network's `ddns/disable` sub-resource — the API declares no fields for this endpoint.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read the network envelope's `ddns` field (`eero.api.networks.NetworksAPI.get_network`) first, and skip the write when DDNS is already disabled. Never retry a failed write in a loop.

Called by [`EeroClient.disable_ddns`](/reference/client/ddns/#disable_ddns).

### enable

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable dynamic DNS for a network.

```python
async def enable(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `ddns/enable` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a PUT with no request body to the network's `ddns/enable` sub-resource — the API declares no fields for this endpoint.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read the network envelope's `ddns` field (`eero.api.networks.NetworksAPI.get_network`) first, and skip the write when DDNS is already enabled. Never retry a failed write in a loop.

Called by [`EeroClient.enable_ddns`](/reference/client/ddns/#enable_ddns).
