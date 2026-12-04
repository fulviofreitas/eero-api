---
title: "AC compatibility"
description: "EeroClient methods for AC compatibility (api.ac_compat): signatures, parameters, return values and side effects."
sidebar:
  order: 1
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.ac_compat`](/reference/domains/ac-compat/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_ac_compat`](#get_ac_compat) | Get AC compatibility | explicit or preferred |

## Reference

### get_ac_compat

```python
async def get_ac_compat(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get AC compatibility - returns raw Eero API response.

**Wraps:** [`api.ac_compat.get_ac_compat`](/reference/domains/ac-compat/#get_ac_compat)
