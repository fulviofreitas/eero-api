---
title: "reservations — ReservationsAPI"
description: "ReservationsAPI (api.reservations) methods that list, create, update, and delete DHCP reservations, with signatures, parameters, return values, and side effects."
sidebar:
  label: "reservations"
  order: 26
---

Access `ReservationsAPI` as `api.reservations` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/reservations/).

## Methods

| Method | Description |
|---|---|
| [`create_reservation`](#create_reservation) | Create a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_reservation`](#delete_reservation) | Delete a DHCP reservation. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_reservations`](#get_reservations) | Get DHCP reservations. |
| [`update_reservation`](#update_reservation) | Update a DHCP reservation via its own URL. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### create_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create a DHCP reservation.

```python
async def create_reservation(
    network: str,
    reservation_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network. |
| `reservation_data` | `Dict[str, Any]` | Required | Reservation body, passed through unchanged. The API's declared fields are `description`, `ip`, `mac`, `public_static_ip`. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `reservations` link when supplied. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.create_reservation`](/reference/client/reservations/#create_reservation).

### delete_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete a DHCP reservation.

```python
async def delete_reservation(
    network: str,
    reservation: str,
    *,
    delete_forwards: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network. |
| `reservation` | `str` | Required | The reservation's bare ID, path, or absolute URL. |
| `delete_forwards` | `Optional[bool]` | `None` | When supplied, sent as the query parameter `delete_forwards=true`/`false` to control whether port forwards referencing this reservation's IP are also deleted. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.delete_reservation`](/reference/client/reservations/#delete_reservation).

### get_reservations

Get DHCP reservations.

```python
async def get_reservations(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network` | `str` | Required | ID of the network to get reservations from. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The cached network envelope, if the caller has one. Preferred over `network` to resolve the `reservations` link when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.get_reservations`](/reference/client/reservations/#get_reservations).

### update_reservation

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update a DHCP reservation via its own URL.

```python
async def update_reservation(
    reservation: Any,
    data: Dict[str, Any],
    *,
    network: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `reservation` | `Any` | Required | The reservation's bare ID (requires `network`), its own path/absolute URL, or its cached envelope. |
| `data` | `Dict[str, Any]` | Required | Reservation body, passed through unchanged. |
| `network` | `Optional[str]` | `None` | ID of the network the reservation belongs to. Required only when `reservation` is a bare ID. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `reservation` cannot be resolved to a URL
- `EeroAPIException`: If the API returns an error

Called by [`EeroClient.update_reservation`](/reference/client/reservations/#update_reservation).
