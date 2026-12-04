---
title: "Entitlements"
description: "EeroClient methods that read premium features, model capabilities, and premium customer status, with signatures, parameters, return values, and side effects."
sidebar:
  order: 15
---

These are `EeroClient` methods that wrap [`api.entitlements`](/reference/domains/entitlements/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_entitlement_features`](#get_entitlement_features) | Get the network's entitled features. |
| [`get_model_capabilities`](#get_model_capabilities) | Get eero model capabilities for the network. |
| [`get_premium_customer`](#get_premium_customer) | Get the account's premium customer record. |
| [`get_upsell_features`](#get_upsell_features) | Get the network's upsell features (verified read). |

## Reference

### get_entitlement_features

Get the network's entitled features.

```python
async def get_entitlement_features(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Verified read. Any premium-status interpretation belongs to the caller.

Wraps [`api.entitlements.get_features`](/reference/domains/entitlements/#get_features).

### get_model_capabilities

Get eero model capabilities for the network.

```python
async def get_model_capabilities(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.entitlements.get_model_capabilities`](/reference/domains/entitlements/#get_model_capabilities).

### get_premium_customer

Get the account's premium customer record.

```python
async def get_premium_customer() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.entitlements.get_premium_customer`](/reference/domains/entitlements/#get_premium_customer).

### get_upsell_features

Get the network's upsell features (verified read).

```python
async def get_upsell_features(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.entitlements.get_upsell_features`](/reference/domains/entitlements/#get_upsell_features).
