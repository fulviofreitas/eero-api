---
title: "DHCP reservations"
description: "EeroClient methods that list, create, update, and delete DHCP reservations, with signatures, parameters, return values, and side effects."
sidebar:
  order: 26
---

These are `EeroClient` methods that wrap [`api.reservations`](/reference/domains/reservations/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`create_reservation`](#create_reservation) | Create a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_reservation`](#delete_reservation) | Delete a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_reservations`](#get_reservations) | Get DHCP reservations. |
| [`update_reservation`](#update_reservation) | Update a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### create_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create a DHCP reservation.

```python
async def create_reservation(
    reservation_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `reservation_data` | `Dict[str, Any]` | Required | Reservation body, passed through unchanged. The API's declared fields are `description`, `ip`, `mac`, `public_static_ip`. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.reservations.create_reservation`](/reference/domains/reservations/#create_reservation).

### delete_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a DHCP reservation.

```python
async def delete_reservation(
    reservation_id: str,
    network_id: Optional[str] = None,
    *,
    delete_forwards: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `reservation_id` | `str` | Required | ID of the reservation. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `delete_forwards` | `Optional[bool]` | `None` | When supplied, sent as the query parameter `delete_forwards=true`/`false` to control whether port forwards referencing this reservation's IP are also deleted. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.reservations.delete_reservation`](/reference/domains/reservations/#delete_reservation).

### get_reservations

Get DHCP reservations.

```python
async def get_reservations(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.reservations.get_reservations`](/reference/domains/reservations/#get_reservations).

### update_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a DHCP reservation.

```python
async def update_reservation(
    reservation_id: str,
    reservation_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `reservation_id` | `str` | Required | ID of the reservation. |
| `reservation_data` | `Dict[str, Any]` | Required | — |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.reservations.update_reservation`](/reference/domains/reservations/#update_reservation).
