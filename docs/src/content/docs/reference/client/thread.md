---
title: "Thread"
description: "EeroClient methods for Thread (api.thread): signatures, parameters, return values and side effects."
sidebar:
  order: 33
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.thread`](/reference/domains/thread/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_thread`](#get_thread) | Get Thread status | explicit or preferred |
| [`regenerate_thread_credentials`](#regenerate_thread_credentials) | Regenerate Thread network credentials | explicit or preferred |
| [`set_thread_enabled`](#set_thread_enabled) | Enable or disable Thread | explicit or preferred |
| [`update_thread`](#update_thread) | Update Thread configuration | explicit or preferred |

## Reference

### get_thread

```python
async def get_thread(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get Thread status - returns raw Eero API response.

**Wraps:** [`api.thread.get_thread`](/reference/domains/thread/#get_thread)

### regenerate_thread_credentials

```python
async def regenerate_thread_credentials(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.thread.regenerate_thread_credentials` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Regenerate Thread network credentials - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network. The
response is documented to carry a `network` key of unknown
shape -- this method returns it unmodified.
:::

**Wraps:** [`api.thread.regenerate_thread_credentials`](/reference/domains/thread/#regenerate_thread_credentials)

### set_thread_enabled

```python
async def set_thread_enabled(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Enable or disable Thread - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_thread` first, and
only issue this write when the stored value differs from the
desired one.
:::

**Wraps:** [`api.thread.set_thread_enabled`](/reference/domains/thread/#set_thread_enabled)

### update_thread

```python
async def update_thread(
    *,
    thread_enable: Optional[bool] = None,
    enable_credential_syncing: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.thread.update_thread` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Update Thread configuration - returns raw Eero API response.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_thread` first, and
only issue this write when the stored configuration differs from
the desired one.
:::

**Wraps:** [`api.thread.update_thread`](/reference/domains/thread/#update_thread)
