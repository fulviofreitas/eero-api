---
title: "thread — ThreadAPI"
description: "Thread API for Eero: the 4 public members of ThreadAPI (api.thread)."
sidebar:
  label: "thread"
  order: 33
---

`ThreadAPI` is reached as `api.thread` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ThreadAPI` |
| Module | `eero.api.thread` |
| Access | `api.thread` |

## Class docstring

Thread API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_thread`](#get_thread) | async | Get Thread status |
| [`regenerate_thread_credentials`](#regenerate_thread_credentials) | async | Regenerate Thread network credentials |
| [`set_thread_enabled`](#set_thread_enabled) | async | Enable or disable Thread |
| [`update_thread`](#update_thread) | async | Update Thread configuration |

## Reference

### get_thread

```python
async def get_thread(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get Thread status - returns raw Eero API response.

GETs the network's `thread` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `thread` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_thread`](/reference/client/thread/#get_thread)

### regenerate_thread_credentials

```python
async def regenerate_thread_credentials(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Regenerate Thread network credentials - returns raw Eero API response.

Issues a POST with the two-character body `""` to the literal
`networks/{id}/thread` path.

:::caution
This write has not been confirmed against a live network. The
response is documented to carry a `network` key of unknown
shape -- this method returns it unmodified but logs nothing of
its contents.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.regenerate_thread_credentials`](/reference/client/thread/#regenerate_thread_credentials)

### set_thread_enabled

```python
async def set_thread_enabled(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Enable or disable Thread - returns raw Eero API response.

Alias of `update_thread(thread_enable=...)`: issues a JSON PUT
(`{"thread_enable": bool}`) to the literal `networks/{id}/thread`
path. The `enabled` key this method used to send is not in the
observed spec.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_thread` first, and
only issue this write when the stored value differs from the
desired one.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `enabled`: True to enable Thread, False to disable.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_thread_enabled`](/reference/client/thread/#set_thread_enabled)

### update_thread

```python
async def update_thread(
    network_id: str,
    *,
    thread_enable: Optional[bool] = None,
    enable_credential_syncing: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Update Thread configuration - returns raw Eero API response.

Issues a JSON PUT to the literal `networks/{id}/thread` path with
exactly the keys supplied among `thread_enable` and
`enable_credential_syncing`.

:::caution
This write has not been confirmed against a live network. Follow
the read-compare-skip discipline: read `get_thread` first, and
only issue this write when the stored configuration differs from
the desired one.
:::

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `thread_enable`: Optional Thread enable/disable flag. Omitted from the request body when `None`.
- `enable_credential_syncing`: Optional Thread credential-syncing flag. Omitted from the request body when `None`.
- `parent`: Unused; accepted for signature consistency with the rest of this family. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither field is supplied
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_thread`](/reference/client/thread/#update_thread)
