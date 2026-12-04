---
title: "OUI check"
description: "EeroClient methods for OUI check (api.ouicheck): signatures, parameters, return values and side effects."
sidebar:
  order: 22
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.ouicheck`](/reference/domains/ouicheck/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`get_ouicheck`](#get_ouicheck) | Get OUI check | explicit or preferred |

## Reference

### get_ouicheck

```python
async def get_ouicheck(
    network_id: Optional[str] = None,
    *,
    serial: str,
    version: str,
) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get OUI check - returns raw Eero API response.

**Parameters**

- `network_id`: ID of the network (uses preferred if None).
- `serial`: Serial number of the eero hardware being checked.
- `version`: Firmware/hardware version string of the eero hardware being checked.

**Wraps:** [`api.ouicheck.get_ouicheck`](/reference/domains/ouicheck/#get_ouicheck)
