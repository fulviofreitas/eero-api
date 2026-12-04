---
title: "Port forwards"
description: "EeroClient methods for Port forwards (api.forwards): signatures, parameters, return values and side effects."
sidebar:
  order: 17
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.forwards`](/reference/domains/forwards/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`create_forward`](#create_forward) | Create a port forward | explicit or preferred |
| [`delete_forward`](#delete_forward) | Delete a port forward | explicit or preferred |
| [`get_forwards`](#get_forwards) | Get port forwards | explicit or preferred |
| [`update_forward`](#update_forward) | Update a port forward | explicit or preferred |

## Reference

### create_forward

```python
async def create_forward(
    forward_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.forwards.create_forward` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Create a port forward - returns raw Eero API response.

**Wraps:** [`api.forwards.create_forward`](/reference/domains/forwards/#create_forward)

### delete_forward

```python
async def delete_forward(
    forward_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.forwards.delete_forward` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Delete a port forward - returns raw Eero API response.

**Wraps:** [`api.forwards.delete_forward`](/reference/domains/forwards/#delete_forward)

### get_forwards

```python
async def get_forwards(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get port forwards - returns raw Eero API response.

**Wraps:** [`api.forwards.get_forwards`](/reference/domains/forwards/#get_forwards)

### update_forward

```python
async def update_forward(
    forward_id: str,
    forward_data: Dict[str, Any],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.forwards.update_forward` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Update a port forward - returns raw Eero API response.

**Wraps:** [`api.forwards.update_forward`](/reference/domains/forwards/#update_forward)
