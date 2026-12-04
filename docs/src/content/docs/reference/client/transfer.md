---
title: "Transfer"
description: "EeroClient methods for Transfer (api.transfer): signatures, parameters, return values and side effects."
sidebar:
  order: 34
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.transfer`](/reference/domains/transfer/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_transfer_stats`](#get_transfer_stats) | Get transfer statistics | explicit or preferred |

## Reference

### get_transfer_stats

```python
async def get_transfer_stats(
    network_id: Optional[str] = None,
    device_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get transfer statistics - returns raw Eero API response.

**Wraps:** [`api.transfer.get_transfer_stats`](/reference/domains/transfer/#get_transfer_stats)
