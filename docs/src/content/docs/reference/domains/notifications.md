---
title: "notifications — NotificationsAPI"
description: "NotificationsAPI (api.notifications) methods that read notification history and settings, mark notifications read, and set push settings, with signatures, parameters, return values, and side effects."
sidebar:
  label: "notifications"
  order: 21
---

Access `NotificationsAPI` as `api.notifications` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/notifications/).

## Methods

| Method | Description |
|---|---|
| [`get_history`](#get_history) | Get the network's notification history. |
| [`get_settings`](#get_settings) | Get the network's notification settings. |
| [`has_unread`](#has_unread) | Check whether the network has unread notifications. |
| [`mark_read`](#mark_read) | Mark the network's notifications as read. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_push_settings`](#set_push_settings) | Set the account's push notification settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_settings`](#set_settings) | Set the network's notification settings. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_history

Get the network's notification history.

```python
async def get_history(
    network_id: str,
    *,
    timestamp: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `timestamp` | `Optional[str]` | `None` | Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/notifications_history` with the optional query parameter `timestamp`.

Called by [`EeroClient.get_notification_history`](/reference/client/notifications/#get_notification_history).

### get_settings

Get the network's notification settings.

```python
async def get_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/notifications`. The response's `data` field carries one boolean per event key, e.g. `"network.updated"`, `"device.new"`, `"permissions.updates"`.

Called by [`EeroClient.get_notification_settings`](/reference/client/notifications/#get_notification_settings).

### has_unread

Check whether the network has unread notifications.

```python
async def has_unread(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `networks/{id}/notifications/has_unread`. Returns a `has_unread` boolean field in `data`.

Called by [`EeroClient.has_unread_notifications`](/reference/client/notifications/#has_unread_notifications).

### mark_read

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Mark the network's notifications as read.

```python
async def mark_read(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Issues a POST with the two-character body `""` — the shape the API accepts for this parameterless operation — to `networks/{id}/notifications/mark_read`.

**Warning:** This write's side effects have not been confirmed against a live network. Follow the read-compare-skip discipline: call `has_unread` first and skip the write when there is nothing unread. Do not retry on failure.

Called by [`EeroClient.mark_notifications_read`](/reference/client/notifications/#mark_notifications_read).

### set_push_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's push notification settings.

```python
async def set_push_settings(settings: Mapping[str, bool]) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `settings` | `Mapping[str, bool]` | Required | The caller-supplied push-settings mapping, sent as-is as the JSON request body. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Issues a JSON PUT of `settings` to `/2.2/account/push_settings` exactly as supplied. The API declares this body as a `PushSettings` object; the account-level push toggles it accepts are `networkOffline` and `nodeOffline` (both booleans). No validation beyond requiring a mapping is performed — the SDK does not enforce a closed set of keys.

**Warning:** This write's side effects have not been confirmed against a live account. Follow the read-compare-skip discipline where possible and do not retry on failure.

Called by [`EeroClient.set_push_settings`](/reference/client/notifications/#set_push_settings).

### set_settings

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the network's notification settings.

```python
async def set_settings(
    network_id: str,
    settings: Mapping[str, bool],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `settings` | `Mapping[str, bool]` | Required | The caller-supplied per-event boolean mapping, sent as-is as the JSON request body. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Issues a JSON PUT of `settings` to `networks/{id}/notifications` exactly as supplied. Each key is a per-event boolean named as the API declares it, e.g. `"network.updated"`, `"device.new"`, `"permissions.updates"`, `"backup.internet.status.change"`; keys containing dots are sent verbatim (the API's own field names use dots). No validation is performed beyond requiring a mapping — the SDK does not enforce a closed set of event keys.

**Warning:** This write's side effects have not been confirmed against a live network. Follow the read-compare-skip discipline: call `get_settings` first and only issue this write when the stored configuration differs from the desired one. Do not retry on failure.

Called by [`EeroClient.set_notification_settings`](/reference/client/notifications/#set_notification_settings).
