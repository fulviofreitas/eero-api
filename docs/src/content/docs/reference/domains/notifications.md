---
title: "notifications — NotificationsAPI"
description: "Notifications API for Eero: the 6 public members of NotificationsAPI (api.notifications)."
sidebar:
  label: "notifications"
  order: 21
---

`NotificationsAPI` is reached as `api.notifications` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `NotificationsAPI` |
| Module | `eero.api.notifications` |
| Access | `api.notifications` |

## Class docstring

Notifications API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_history`](#get_history) | async | Get the network's notification history |
| [`get_settings`](#get_settings) | async | Get the network's notification settings |
| [`has_unread`](#has_unread) | async | Check whether the network has unread notifications |
| [`mark_read`](#mark_read) | async | Mark the network's notifications as read |
| [`set_push_settings`](#set_push_settings) | async | Set the account's push notification settings |
| [`set_settings`](#set_settings) | async | Set the network's notification settings |

## Reference

### get_history

```python
async def get_history(
    network_id: str,
    *,
    timestamp: Optional[str] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's notification history -- returns raw Eero API response.

Operation: GET `networks/{id}/notifications_history` with the
optional query parameter `timestamp`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `timestamp`: Optional pagination cursor, sent as the `timestamp` query parameter. Omitted from the request when `None`.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_notification_history`](/reference/client/notifications/#get_notification_history)

### get_settings

```python
async def get_settings(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's notification settings -- returns raw Eero API response.

Operation: GET `networks/{id}/notifications`. The response's
`data` field carries one boolean per event key, e.g.
`"network.updated"`, `"device.new"`, `"permissions.updates"`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_notification_settings`](/reference/client/notifications/#get_notification_settings)

### has_unread

```python
async def has_unread(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Check whether the network has unread notifications -- raw response.

Operation: GET `networks/{id}/notifications/has_unread`. Returns a
`has_unread` boolean field in `data`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.has_unread_notifications`](/reference/client/notifications/#has_unread_notifications)

### mark_read

```python
async def mark_read(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Mark the network's notifications as read -- returns raw Eero API response.

Issues a POST with the two-character body `""` -- the shape the
API accepts for this parameterless operation -- to
`networks/{id}/notifications/mark_read`.

:::caution
This write's side effects have not been confirmed against a
live network. Follow the read-compare-skip discipline: call
`has_unread` first and skip the write when there is nothing
unread. Do not retry on failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.mark_notifications_read`](/reference/client/notifications/#mark_notifications_read)

### set_push_settings

```python
async def set_push_settings(settings: Mapping[str, bool]) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's push notification settings -- returns raw Eero API response.

Issues a JSON PUT of `settings` to `/2.2/account/push_settings`
exactly as supplied. The API declares this body as a
`PushSettings` object; the account-level push toggles it accepts
are `networkOffline` and `nodeOffline` (both booleans). No
validation beyond requiring a mapping is performed -- the SDK does
not enforce a closed set of keys.

:::caution
This write's side effects have not been confirmed against a
live account. Follow the read-compare-skip discipline where
possible and do not retry on failure.
:::

**Parameters**

- `settings`: The caller-supplied push-settings mapping, sent as-is as the JSON request body.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.set_push_settings`](/reference/client/notifications/#set_push_settings)

### set_settings

```python
async def set_settings(
    network_id: str,
    settings: Mapping[str, bool],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the network's notification settings -- returns raw Eero API response.

Issues a JSON PUT of `settings` to `networks/{id}/notifications`
exactly as supplied. Each key is a per-event boolean named as the
API declares it, e.g. `"network.updated"`, `"device.new"`,
`"permissions.updates"`, `"backup.internet.status.change"`; keys
containing dots are sent verbatim (the API's own field names use
dots). No validation is performed beyond requiring a mapping --
the SDK does not enforce a closed set of event keys.

:::caution
This write's side effects have not been confirmed against a
live network. Follow the read-compare-skip discipline: call
`get_settings` first and only issue this write when the stored
configuration differs from the desired one. Do not retry on
failure.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `settings`: The caller-supplied per-event boolean mapping, sent as-is as the JSON request body.
- `parent`: The network's own cached envelope, if the caller has one. Preferred over `network_id` to resolve the base URL when supplied. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.set_notification_settings`](/reference/client/notifications/#set_notification_settings)
