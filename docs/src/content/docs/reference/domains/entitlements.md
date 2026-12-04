---
title: "entitlements — EntitlementsAPI"
description: "EntitlementsAPI (api.entitlements) methods that read premium features, model capabilities, and premium customer status, with signatures, parameters, return values, and side effects."
sidebar:
  label: "entitlements"
  order: 15
---

Access `EntitlementsAPI` as `api.entitlements` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/entitlements/).

## Methods

| Method | Description |
|---|---|
| [`get_features`](#get_features) | Get the network's entitled features. |
| [`get_model_capabilities`](#get_model_capabilities) | Get eero model capabilities for a network. |
| [`get_premium_customer`](#get_premium_customer) | Get the premium customer record. |
| [`get_upsell_features`](#get_upsell_features) | Get the network's upsell features. |

## Reference

### get_features

Get the network's entitled features.

```python
async def get_features(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `/2.2/entitlements/networks/{id}/features`. The SDK returns the entitled-features envelope exactly as the API sends it; any premium-status interpretation belongs to the caller.

Called by [`EeroClient.get_entitlement_features`](/reference/client/entitlements/#get_entitlement_features).

### get_model_capabilities

Get eero model capabilities for a network.

```python
async def get_model_capabilities(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | The network's bare ID. Sent verbatim as the `networkId` query parameter — this endpoint has no path-scoped variant, so id/path/URL polymorphism does not apply here. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `/2.2/eero_models/capabilities` with the query parameter `networkId` (this exact casing on the wire).

Called by [`EeroClient.get_model_capabilities`](/reference/client/entitlements/#get_model_capabilities).

### get_premium_customer

Get the premium customer record.

```python
async def get_premium_customer() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `/2.2/premium/customer`. The SDK returns the customer envelope exactly as the API sends it; any premium-status interpretation belongs to the caller.

Called by [`EeroClient.get_premium_customer`](/reference/client/entitlements/#get_premium_customer).

### get_upsell_features

Get the network's upsell features.

```python
async def get_upsell_features(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated.
- `EeroAPIException`: If the API returns an error.

Operation: GET `/2.2/entitlements/networks/{id}/upsell_features`. The SDK returns the upsell-features envelope exactly as the API sends it; any premium-status interpretation belongs to the caller.

Called by [`EeroClient.get_upsell_features`](/reference/client/entitlements/#get_upsell_features).
