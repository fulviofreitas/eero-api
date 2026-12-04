---
title: "Notifications"
description: "EeroClient methods for Notifications (api.notifications): signatures, parameters, return values and side effects."
sidebar:
  order: 21
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.notifications`](/reference/domains/notifications/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_notification_history`](#get_notification_history) | Get notification history (verified read) | explicit or preferred |
| [`get_notification_settings`](#get_notification_settings) | Get notification settings (verified read) | explicit or preferred |
| [`has_unread_notifications`](#has_unread_notifications) | Get the unread-notifications flag (verified read) | explicit or preferred |
| [`mark_notifications_read`](#mark_notifications_read) | Mark notifications read (unverified write) | explicit or preferred |
| [`set_notification_settings`](#set_notification_settings) | Set notification settings | explicit or preferred |
| [`set_push_settings`](#set_push_settings) | Set the account's push settings (unverified write) | — |

## Reference

### get_notification_history

```python
async def get_notification_history(
    network_id: Optional[str] = None,
    *,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get notification history - returns raw Eero API response (verified read).

**Wraps:** [`api.notifications.get_history`](/reference/domains/notifications/#get_history)

### get_notification_settings

```python
async def get_notification_settings(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get notification settings - returns raw Eero API response (verified read).

**Wraps:** [`api.notifications.get_settings`](/reference/domains/notifications/#get_settings)

### has_unread_notifications

```python
async def has_unread_notifications(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the unread-notifications flag - returns raw Eero API response (verified read).

**Wraps:** [`api.notifications.has_unread`](/reference/domains/notifications/#has_unread)

### mark_notifications_read

```python
async def mark_notifications_read(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.notifications.mark_read` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Mark notifications read - returns raw Eero API response (unverified write).

**Wraps:** [`api.notifications.mark_read`](/reference/domains/notifications/#mark_read)

### set_notification_settings

```python
async def set_notification_settings(
    settings: Mapping[str, bool],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.notifications.set_settings` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
- Invalidates the related cached sections after the call.
:::

Set notification settings - returns raw Eero API response.

Unverified write; read the settings first and skip when unchanged.

**Wraps:** [`api.notifications.set_settings`](/reference/domains/notifications/#set_settings)

### set_push_settings

```python
async def set_push_settings(settings: Mapping[str, bool]) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.notifications.set_push_settings` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's push settings - returns raw Eero API response (unverified write).

**Wraps:** [`api.notifications.set_push_settings`](/reference/domains/notifications/#set_push_settings)
