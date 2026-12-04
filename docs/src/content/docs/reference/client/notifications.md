---
title: "Notifications"
description: "EeroClient methods that read notification history and settings, mark notifications read, and set push settings, with signatures, parameters, return values, and side effects."
sidebar:
  order: 21
---

These are `EeroClient` methods that wrap [`api.notifications`](/reference/domains/notifications/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_notification_history`](#get_notification_history) | Get notification history (verified read). |
| [`get_notification_settings`](#get_notification_settings) | Get notification settings (verified read). |
| [`has_unread_notifications`](#has_unread_notifications) | Get the unread-notifications flag (verified read). |
| [`mark_notifications_read`](#mark_notifications_read) | Mark notifications read. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_notification_settings`](#set_notification_settings) | Set notification settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_push_settings`](#set_push_settings) | Set the account's push settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_notification_history

Get notification history (verified read).

```python
async def get_notification_history(
    network_id: Optional[str] = None,
    *,
    timestamp: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |
| `timestamp` | `Optional[str]` | `None` | Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.notifications.get_history`](/reference/domains/notifications/#get_history).

### get_notification_settings

Get notification settings (verified read).

```python
async def get_notification_settings(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.notifications.get_settings`](/reference/domains/notifications/#get_settings).

### has_unread_notifications

Get the unread-notifications flag (verified read).

```python
async def has_unread_notifications(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.notifications.has_unread`](/reference/domains/notifications/#has_unread).

### mark_notifications_read

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Mark notifications read.

```python
async def mark_notifications_read(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.notifications.mark_read`](/reference/domains/notifications/#mark_read).

### set_notification_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set notification settings.

```python
async def set_notification_settings(
    settings: Mapping[str, bool],
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `settings` | `Mapping[str, bool]` | Required | The caller-supplied per-event boolean mapping, sent as-is as the JSON request body. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Unverified write; read the settings first and skip when unchanged.

Wraps [`api.notifications.set_settings`](/reference/domains/notifications/#set_settings).

### set_push_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's push settings.

```python
async def set_push_settings(settings: Mapping[str, bool]) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `settings` | `Mapping[str, bool]` | Required | The caller-supplied push-settings mapping, sent as-is as the JSON request body. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.notifications.set_push_settings`](/reference/domains/notifications/#set_push_settings).
