---
title: "blacklist — BlacklistAPI"
description: "Device Blacklist API for Eero: the 3 public members of BlacklistAPI (api.blacklist)."
sidebar:
  label: "blacklist"
  order: 5
---

`BlacklistAPI` is reached as `api.blacklist` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `BlacklistAPI` |
| Module | `eero.api.blacklist` |
| Access | `api.blacklist` |

## Class docstring

Device Blacklist API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`add_to_blacklist`](#add_to_blacklist) | async | Add a device to the blacklist |
| [`get_blacklist`](#get_blacklist) | async | Get blacklisted devices |
| [`remove_from_blacklist`](#remove_from_blacklist) | async | Remove a device from the blacklist |

## Reference

### add_to_blacklist

```python
async def add_to_blacklist(
    network: str,
    mac: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Add a device to the blacklist - returns raw Eero API response.

Sends a form-encoded `mac` field, the API's declared request shape
for this operation.

:::note
Live-verified 2026-10-06 against API 2.2 with the form-encoded
`mac` shape (device blocked, then unblocked via
`remove_from_blacklist`; no mesh reboot). Follow the
read-compare-skip discipline: call `get_blacklist` after the
write to confirm the device was added, and do not retry on
failure.
:::

**Parameters**

- `network`: The network's bare ID, path, or absolute URL.
- `mac`: MAC address of the device to blacklist (colon-separated, e.g. `"00:00:5e:00:53:01"`).
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.add_to_blacklist`](/reference/client/blacklist/#add_to_blacklist)

### get_blacklist

```python
async def get_blacklist(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get blacklisted devices - returns raw Eero API response.

**Parameters**

- `network`: The network's bare ID, path, or absolute URL.
- `parent`: The cached network envelope (full or `data`), if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_blacklist`](/reference/client/blacklist/#get_blacklist)

### remove_from_blacklist

```python
async def remove_from_blacklist(
    network: str,
    mac_or_device_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Remove a device from the blacklist - returns raw Eero API response.

Live-verified (issue [#109](https://github.com/fulviofreitas/eero-api/issues/109)): a blacklisted entry's `device_id` is
the MAC address with colons stripped, so both the raw MAC and the
colon-stripped form are accepted as the URL segment.

**Parameters**

- `network`: The network's bare ID, path, or absolute URL.
- `mac_or_device_id`: MAC address or device ID to remove from the blacklist.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.remove_from_blacklist`](/reference/client/blacklist/#remove_from_blacklist)
