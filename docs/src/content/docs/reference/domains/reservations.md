---
title: "reservations — ReservationsAPI"
description: "DHCP Reservations API for Eero: the 4 public members of ReservationsAPI (api.reservations)."
sidebar:
  label: "reservations"
  order: 26
---

`ReservationsAPI` is reached as `api.reservations` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ReservationsAPI` |
| Module | `eero.api.reservations` |
| Access | `api.reservations` |

## Class docstring

DHCP Reservations API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`create_reservation`](#create_reservation) | async | Create a DHCP reservation |
| [`delete_reservation`](#delete_reservation) | async | Delete a DHCP reservation |
| [`get_reservations`](#get_reservations) | async | Get DHCP reservations |
| [`update_reservation`](#update_reservation) | async | Update a DHCP reservation via its own URL |

## Reference

### create_reservation

```python
async def create_reservation(
    network: str,
    reservation_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Create a DHCP reservation - returns raw Eero API response.

**Parameters**

- `network`: ID of the network.
- `reservation_data`: Reservation body, passed through unchanged. The API's declared fields are `description`, `ip`, `mac`, `public_static_ip`.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `reservations` link when supplied.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_reservation`](/reference/client/reservations/#create_reservation)

### delete_reservation

```python
async def delete_reservation(
    network: str,
    reservation: str,
    *,
    delete_forwards: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Delete a DHCP reservation - returns raw Eero API response.

**Parameters**

- `network`: ID of the network.
- `reservation`: The reservation's bare ID, path, or absolute URL.
- `delete_forwards`: When supplied, sent as the query parameter `delete_forwards=true`/`false` to control whether port forwards referencing this reservation's IP are also deleted. Omitted from the request when `None`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_reservation`](/reference/client/reservations/#delete_reservation)

### get_reservations

```python
async def get_reservations(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get DHCP reservations - returns raw Eero API response.

**Parameters**

- `network`: ID of the network to get reservations from.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `reservations` link when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_reservations`](/reference/client/reservations/#get_reservations)

### update_reservation

```python
async def update_reservation(
    reservation: Any,
    data: Dict[str, Any],
    *,
    network: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Update a DHCP reservation via its own URL - returns raw Eero API response.

**Parameters**

- `reservation`: The reservation's bare ID (requires `network`), its own path/absolute URL, or its cached envelope.
- `data`: Reservation body, passed through unchanged.
- `network`: ID of the network the reservation belongs to. Required only when `reservation` is a bare ID.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `reservation` cannot be resolved to a URL
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_reservation`](/reference/client/reservations/#update_reservation)
