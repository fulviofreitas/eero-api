---
title: "entitlements — EntitlementsAPI"
description: "Entitlements API for Eero: the 4 public members of EntitlementsAPI (api.entitlements)."
sidebar:
  label: "entitlements"
  order: 15
---

`EntitlementsAPI` is reached as `api.entitlements` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `EntitlementsAPI` |
| Module | `eero.api.entitlements` |
| Access | `api.entitlements` |

## Class docstring

Entitlements API for Eero.

All methods return raw, unmodified JSON responses from the Eero Cloud
API. Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_features`](#get_features) | async | Get the network's entitled features |
| [`get_model_capabilities`](#get_model_capabilities) | async | Get eero model capabilities for a network |
| [`get_premium_customer`](#get_premium_customer) | async | Get the premium customer record |
| [`get_upsell_features`](#get_upsell_features) | async | Get the network's upsell features |

## Reference

### get_features

```python
async def get_features(network_id: str) -> Dict[str, Any]: ...
```

Get the network's entitled features -- returns raw Eero API response.

Operation: GET `/2.2/entitlements/networks/{id}/features`. The SDK
returns the entitled-features envelope exactly as the API sends it;
any premium-status interpretation belongs to the caller.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_entitlement_features`](/reference/client/entitlements/#get_entitlement_features)

### get_model_capabilities

```python
async def get_model_capabilities(network_id: str) -> Dict[str, Any]: ...
```

Get eero model capabilities for a network -- returns raw Eero API response.

Operation: GET `/2.2/eero_models/capabilities` with the query
parameter `networkId` (this exact casing on the wire).

**Parameters**

- `network_id`: The network's bare ID. Sent verbatim as the `networkId` query parameter -- this endpoint has no path-scoped variant, so id/path/URL polymorphism does not apply here.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_model_capabilities`](/reference/client/entitlements/#get_model_capabilities)

### get_premium_customer

```python
async def get_premium_customer() -> Dict[str, Any]: ...
```

Get the premium customer record -- returns raw Eero API response.

Operation: GET `/2.2/premium/customer`. The SDK returns the
customer envelope exactly as the API sends it; any premium-status
interpretation belongs to the caller.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_premium_customer`](/reference/client/entitlements/#get_premium_customer)

### get_upsell_features

```python
async def get_upsell_features(network_id: str) -> Dict[str, Any]: ...
```

Get the network's upsell features -- returns raw Eero API response.

Operation: GET `/2.2/entitlements/networks/{id}/upsell_features`.
The SDK returns the upsell-features envelope exactly as the API
sends it; any premium-status interpretation belongs to the caller.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

**Client wrapper:** [`EeroClient.get_upsell_features`](/reference/client/entitlements/#get_upsell_features)
