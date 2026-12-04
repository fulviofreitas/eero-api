---
title: "forwards — ForwardsAPI"
description: "Port Forwards API for Eero: the 4 public members of ForwardsAPI (api.forwards)."
sidebar:
  label: "forwards"
  order: 17
---

`ForwardsAPI` is reached as `api.forwards` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `ForwardsAPI` |
| Module | `eero.api.forwards` |
| Access | `api.forwards` |

## Class docstring

Port Forwards API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`create_forward`](#create_forward) | async | Create a port forward |
| [`delete_forward`](#delete_forward) | async | Delete a port forward |
| [`get_forwards`](#get_forwards) | async | Get port forwards |
| [`update_forward`](#update_forward) | async | Update a port forward via its own URL |

## Reference

### create_forward

```python
async def create_forward(
    network: str,
    forward_data: Dict[str, Any],
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Create a port forward - returns raw Eero API response.

**Parameters**

- `network`: ID of the network.
- `forward_data`: Forward body, passed through unchanged. The API's declared fields are `client_port`, `description`, `enabled`, `gateway_port`, `ip`, `protocol`.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `forwards` link when supplied.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_forward`](/reference/client/forwards/#create_forward)

### delete_forward

```python
async def delete_forward(network: str, forward: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Delete a port forward - returns raw Eero API response.

**Parameters**

- `network`: ID of the network.
- `forward`: The forward's bare ID, path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_forward`](/reference/client/forwards/#delete_forward)

### get_forwards

```python
async def get_forwards(
    network: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get port forwards - returns raw Eero API response.

Pinned to API version 2.2 regardless of what version a parent
envelope's published `forwards` link names -- a current
`User-Agent` causes the API to publish this link on 2.3 (see
issue [#135](https://github.com/fulviofreitas/eero-api/issues/135)); the response shape is unchanged across versions, but
this method is pinned for safety, the same as `get_support` and
`get_routing`.

**Parameters**

- `network`: ID of the network to get forwards from.
- `parent`: The cached network envelope, if the caller has one. Preferred over `network` to resolve the `forwards` link when supplied, after being pinned back to 2.2. Never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": [...]}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_forwards`](/reference/client/forwards/#get_forwards)

### update_forward

```python
async def update_forward(
    forward: Any,
    data: Dict[str, Any],
    *,
    network: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Update a port forward via its own URL - returns raw Eero API response.

**Parameters**

- `forward`: The forward's bare ID (requires `network`), its own path/absolute URL, or its cached envelope.
- `data`: Forward body, passed through unchanged.
- `network`: ID of the network the forward belongs to. Required only when `forward` is a bare ID.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `forward` cannot be resolved to a URL
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_forward`](/reference/client/forwards/#update_forward)
