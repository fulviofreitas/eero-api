---
title: "Entitlements"
description: "EeroClient methods for Entitlements (api.entitlements): signatures, parameters, return values and side effects."
sidebar:
  order: 15
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.entitlements`](/reference/domains/entitlements/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_entitlement_features`](#get_entitlement_features) | Get the network's entitled features | explicit or preferred |
| [`get_model_capabilities`](#get_model_capabilities) | Get eero model capabilities for the network | explicit or preferred |
| [`get_premium_customer`](#get_premium_customer) | Get the account's premium customer record | — |
| [`get_upsell_features`](#get_upsell_features) | Get the network's upsell features (verified read) | explicit or preferred |

## Reference

### get_entitlement_features

```python
async def get_entitlement_features(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the network's entitled features - returns raw Eero API response.

Verified read. Any premium-status interpretation belongs to the caller.

**Wraps:** [`api.entitlements.get_features`](/reference/domains/entitlements/#get_features)

### get_model_capabilities

```python
async def get_model_capabilities(
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get eero model capabilities for the network - returns raw Eero API response.

**Wraps:** [`api.entitlements.get_model_capabilities`](/reference/domains/entitlements/#get_model_capabilities)

### get_premium_customer

```python
async def get_premium_customer() -> Dict[str, Any]: ...
```

Get the account's premium customer record - returns raw Eero API response.

**Wraps:** [`api.entitlements.get_premium_customer`](/reference/domains/entitlements/#get_premium_customer)

### get_upsell_features

```python
async def get_upsell_features(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the network's upsell features - returns raw Eero API response (verified read).

**Wraps:** [`api.entitlements.get_upsell_features`](/reference/domains/entitlements/#get_upsell_features)
