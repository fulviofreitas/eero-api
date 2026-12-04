---
title: "DHCP reservations"
description: "EeroClient methods for DHCP reservations (api.reservations): signatures, parameters, return values and side effects."
sidebar:
  order: 26
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.reservations`](/reference/domains/reservations/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`create_reservation`](#create_reservation) | Create a DHCP reservation | explicit or preferred |
| [`delete_reservation`](#delete_reservation) | Delete a DHCP reservation | explicit or preferred |
| [`get_reservations`](#get_reservations) | Get DHCP reservations | explicit or preferred |
| [`update_reservation`](#update_reservation) | Update a DHCP reservation | explicit or preferred |

## Reference

### create_reservation

```python
async def create_reservation(
    reservation_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.reservations.create_reservation` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Create a DHCP reservation - returns raw Eero API response.

**Wraps:** [`api.reservations.create_reservation`](/reference/domains/reservations/#create_reservation)

### delete_reservation

```python
async def delete_reservation(
    reservation_id: str,
    network_id: Optional[str] = None,
    *,
    delete_forwards: Optional[bool] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.reservations.delete_reservation` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Delete a DHCP reservation - returns raw Eero API response.

**Wraps:** [`api.reservations.delete_reservation`](/reference/domains/reservations/#delete_reservation)

### get_reservations

```python
async def get_reservations(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get DHCP reservations - returns raw Eero API response.

**Wraps:** [`api.reservations.get_reservations`](/reference/domains/reservations/#get_reservations)

### update_reservation

```python
async def update_reservation(
    reservation_id: str,
    reservation_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.reservations.update_reservation` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Update a DHCP reservation - returns raw Eero API response.

**Wraps:** [`api.reservations.update_reservation`](/reference/domains/reservations/#update_reservation)
