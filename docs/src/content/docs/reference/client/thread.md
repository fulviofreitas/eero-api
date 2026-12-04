---
title: "Thread"
description: "EeroClient methods that read Thread network settings, enable Thread, update it, and regenerate credentials, with signatures, parameters, return values, and side effects."
sidebar:
  order: 33
---

These are `EeroClient` methods that wrap [`api.thread`](/reference/domains/thread/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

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
async def get_thread(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.thread.get_thread`](/reference/domains/thread/#get_thread).

### regenerate_thread_credentials

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Regenerate Thread network credentials.

```python
async def regenerate_thread_credentials(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. The response is documented to carry a `network` key of unknown shape — this method returns it unmodified.

Wraps [`api.thread.regenerate_thread_credentials`](/reference/domains/thread/#regenerate_thread_credentials).

### set_thread_enabled

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Enable or disable Thread.

```python
async def set_thread_enabled(
    enabled: bool,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | Required | True to enable Thread, False to disable. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_thread` first, and only issue this write when the stored value differs from the desired one.

Wraps [`api.thread.set_thread_enabled`](/reference/domains/thread/#set_thread_enabled).

### update_thread

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update Thread configuration.

```python
async def update_thread(
    *,
    thread_enable: Optional[bool] = None,
    enable_credential_syncing: Optional[bool] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `thread_enable` | `Optional[bool]` | `None` | Optional Thread enable/disable flag. Omitted from the request body when `None`. Keyword-only. |
| `enable_credential_syncing` | `Optional[bool]` | `None` | Optional Thread credential-syncing flag. Omitted from the request body when `None`. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

**Warning:** This write has not been confirmed against a live network. Follow the read-compare-skip discipline: read `get_thread` first, and only issue this write when the stored configuration differs from the desired one.

Wraps [`api.thread.update_thread`](/reference/domains/thread/#update_thread).
