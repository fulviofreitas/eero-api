---
title: "thread — ThreadAPI"
description: "ThreadAPI (api.thread) methods that read Thread network settings, enable Thread, update it, and regenerate credentials, with signatures, parameters, return values, and side effects."
sidebar:
  label: "thread"
  order: 33
---

Access `ThreadAPI` as `api.thread` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/thread/).

## Methods

| Method | Description |
|---|---|
| [`get_thread`](#get_thread) | Get Thread status. |
| [`regenerate_thread_credentials`](#regenerate_thread_credentials) | Regenerate Thread network credentials. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_thread_enabled`](#set_thread_enabled) | Enable or disable Thread. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_thread`](#update_thread) | Update Thread configuration. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_thread

Get Thread status.

```python
async def get_thread(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `thread` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs the network's `thread` link.

Called by [`EeroClient.get_thread`](/reference/client/thread/#get_thread).

### regenerate_thread_credentials

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Regenerate Thread network credentials.

```python
async def regenerate_thread_credentials(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a POST with the two-character body `""` to the literal `networks/{id}/thread` path.

**Warning:** This write has not been confirmed against a live network. The response is documented to carry a `network` key of unknown shape — this method returns it unmodified but logs nothing of its contents.

Called by [`EeroClient.regenerate_thread_credentials`](/reference/client/thread/#regenerate_thread_credentials).

### set_thread_enabled

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable Thread.

```python
async def set_thread_enabled(
    network_id: str,
    enabled: bool,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `enabled` | `bool` | Required | True to enable Thread, False to disable. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Alias of `update_thread(thread_enable=...)`: issues a JSON PUT (`{"thread_enable": bool}`) to the literal `networks/{id}/thread` path. The API doesn't recognize the `enabled` key that this method used to send.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_thread` first, and only issue this write when the stored value differs from the desired one.

Called by [`EeroClient.set_thread_enabled`](/reference/client/thread/#set_thread_enabled).

### update_thread

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update Thread configuration.

```python
async def update_thread(
    network_id: str,
    *,
    thread_enable: Optional[bool] = None,
    enable_credential_syncing: Optional[bool] = None,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `thread_enable` | `Optional[bool]` | `None` | Optional Thread enable/disable flag. Omitted from the request body when `None`. Keyword-only. |
| `enable_credential_syncing` | `Optional[bool]` | `None` | Optional Thread credential-syncing flag. Omitted from the request body when `None`. Keyword-only. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | Unused; accepted for signature consistency with the rest of this family. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither field is supplied
- `EeroAPIException`: If the API returns an error

Issues a JSON PUT to the literal `networks/{id}/thread` path with exactly the keys supplied among `thread_enable` and `enable_credential_syncing`.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_thread` first, and only issue this write when the stored configuration differs from the desired one.

Called by [`EeroClient.update_thread`](/reference/client/thread/#update_thread).
