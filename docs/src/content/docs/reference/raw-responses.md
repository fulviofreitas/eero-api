---
title: Raw response format
description: The JSON envelope that every eero-api request method returns, when data is an object or a list, how empty and invalid bodies are handled, and how to read fields safely.
---

Every eero-api method that calls the API returns the response body as the Eero cloud API sent it: a `{"meta": ..., "data": ...}` dictionary. This page describes that envelope and shows how to read it safely.

The SDK doesn't rename fields, convert values, fill in defaults, or wrap results in model classes. Turning responses into your own types is up to your code.

## The envelope

A successful response is a dictionary with two keys:

```python
{
    "meta": {"code": 200, "server_time": "2026-01-22T10:00:00.000Z"},
    "data": {...},
}
```

| Key | Contents |
|---|---|
| `meta` | Metadata about the response. `meta.code` repeats the HTTP status, usually `200`. Other keys, such as `server_time`, vary. |
| `data` | The payload. Its shape depends on the endpoint. |

Every request method is typed as returning `Dict[str, Any]`. The SDK enforces no schema, so a field that the API adds tomorrow reaches your code unchanged, and a field that the API drops disappears without an error.

A few methods return something else, because they aren't a single API call. For example, `login()` and `verify()` return `bool`, `set_session_token()` returns `None`, and [`clear_profile_schedule()`](/reference/client/schedule/#clear_profile_schedule) returns a list with one response for each schedule that it deletes. Each method's reference entry states its return type.

## Object or list in `data`

Depending on the endpoint, `data` is an object or a list. Check the shape before you iterate.

| Method | `data` is |
|---|---|
| [`get_devices()`](/reference/client/devices/#get_devices) | A list of devices |
| [`get_eeros()`](/reference/client/eeros/#get_eeros) | A list of eeros |
| [`get_profiles()`](/reference/client/profiles/#get_profiles) | A list of profiles |
| [`get_network()`](/reference/client/networks/#get_network) | An object: one network |
| [`get_account()`](/reference/client/account/#get_account) | An object: the account |
| [`get_networks()`](/reference/client/networks/#get_networks) | Varies; see [The networks listing](#the-networks-listing) |

The following abridged response comes from `get_devices()`:

```python
{
    "meta": {"code": 200, "server_time": "2026-01-22T10:00:00.000Z"},
    "data": [
        {
            "url": "/2.2/networks/YOUR-NETWORK-ID/devices/YOUR-DEVICE-ID",
            "nickname": "Living room TV",
            "mac": "00:00:5e:00:53:01",
            "connected": True,
            "ip": "192.0.2.23",
        }
    ],
}
```

## Empty and invalid responses

| Response from the API | What the method returns or raises |
|---|---|
| HTTP 204 No Content | `{}`, an empty dictionary |
| A 2xx response with an empty or whitespace-only body | `{}` |
| A 2xx body that is a JSON object | The parsed object, unchanged |
| A 2xx body that isn't valid UTF-8 or valid JSON | Raises [`EeroAPIException`](/reference/exceptions/#eeroapiexception) |
| A 2xx body that is valid JSON but not an object, such as a list or a string | Raises `EeroAPIException` |
| A body larger than 10 MiB (`MAX_RESPONSE_BYTES`) | Raises `EeroAPIException` |

Because some writes return `{}`, read `response.get("data")` rather than `response["data"]` when you handle the result of a write.

## Error envelopes

An error response uses the same envelope, with the API's error string in `meta.error`:

```python
{"meta": {"code": 400, "error": "error.form.errors"}, "data": {...}}
```

The SDK never returns an error envelope. It raises an exception and attaches the parsed body, unchanged, to the exception:

- `err.envelope` holds the whole body, or `None` when the body was empty or not a JSON object.
- `err.error_code` holds `meta.error` exactly as the API sent it.

Branch on `err.error_code`, not on the exception message. For the classes and the mapping from status codes, see [Exceptions](/reference/exceptions/). For the error strings, see [Error catalog](/reference/errors/).

```python title="error_envelope.py"
import asyncio

from eero import EeroClient, EeroException


async def main() -> None:
    async with EeroClient() as client:
        try:
            await client.get_device("00:00:5e:00:53:ff")
        except EeroException as err:
            print("Error string:", err.error_code)
            print("Body:", err.envelope)


asyncio.run(main())
```

## Read fields safely

The Eero cloud API is undocumented, and the fields in a response vary between accounts, device types, and firmware versions. Follow these rules:

- **Read `data` first.** `for item in await client.get_devices()` iterates the keys of the envelope, so you get the strings `"meta"` and `"data"` instead of devices.
- **Use `.get()` with a fallback** for every field, including nested objects: `(device.get("usage") or {}).get("down_mbps")`. A missing field isn't an error that the SDK catches for you.
- **Use dictionary access, not attributes.** `network["name"]` and `network.get("name")` work; `network.name` raises `AttributeError`.
- **Check types before you do arithmetic.** A numeric field can be missing, `None`, or a different type. Treat an unknown value as unknown, not as zero.
- **Write one helper per shape** in your own code, rather than repeating `.get()` chains at every call site. When the API changes a shape, you fix one function.

The following program applies these rules:

```python title="safe_access.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        response = await client.get_devices()
        devices = response.get("data")
        if not isinstance(devices, list):
            raise SystemExit(f"Unexpected response shape: {type(devices).__name__}")

        for device in devices:
            name = device.get("nickname") or device.get("hostname") or device.get("mac") or "?"
            down = (device.get("usage") or {}).get("down_mbps")
            print(f"{name}: connected={device.get('connected')} down_mbps={down}")


asyncio.run(main())
```

## The networks listing

The `data` of a `get_networks()` response has three known shapes:

| Shape | Example |
|---|---|
| A list of networks | `"data": [{...}, {...}]` |
| An object with a list under `networks` | `"data": {"networks": [{...}]}` |
| An object with a count container under `networks` or `data` | `"data": {"networks": {"count": 1, "data": [{...}]}}` |

The following helper returns the list of networks for every shape:

```python title="network_list.py"
import asyncio
from typing import Any

from eero import EeroClient, id_from_url


def network_list(response: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the networks from a get_networks() response, whatever its shape."""
    data = response.get("data") or {}
    if isinstance(data, list):
        return data
    items = data.get("networks") or data.get("data") or []
    if isinstance(items, dict):  # {"count": N, "data": [...]}
        items = items.get("data") or []
    return items if isinstance(items, list) else []


async def main() -> None:
    async with EeroClient() as client:
        for network in network_list(await client.get_networks()):
            print(id_from_url(network["url"]), network.get("name"))


asyncio.run(main())
```

### How `EeroClient.get_networks()` builds the listing

The API's `/networks` endpoint lists only the networks that the account owns. The account record lists the networks that the account administers through an invitation. [`EeroClient.get_networks()`](/reference/client/networks/#get_networks) combines them:

- When `/networks` returns networks, the client appends the administered networks after the owned ones, without duplicates. In a count container, it adds them to the inner list and recomputes `count`, if the container has one.
- When `/networks` returns an empty listing, the client builds the listing from the account record. It keeps a count container under its original key, and otherwise returns `{"networks": [...]}`.
- When the account record can't be read, for example because of a rate limit, an empty listing raises that error instead of reporting that there are no networks.
- A listing in an unrecognized shape, such as a string, is returned unchanged.

[`EeroAPI.networks.get_networks()`](/reference/domains/networks/#get_networks) doesn't combine anything. It returns the `/networks` response as the API sends it.

## Resource URLs and IDs

The API identifies resources by a `url` field that holds a host-relative path, such as `/2.2/networks/YOUR-NETWORK-ID`, instead of a bare `id` field. [`id_from_url()`](/reference/utilities/#id_from_url) returns the last path segment, which is the ID that methods take:

```python
from eero import id_from_url

id_from_url("/2.2/networks/YOUR-NETWORK-ID")  # 'YOUR-NETWORK-ID'
id_from_url("YOUR-NETWORK-ID")                # unchanged
```

Wherever a method takes a resource ID, it also accepts the resource's `url` path, or that path joined onto the API host. A URL on any other host or scheme raises `EeroValidationException` before the SDK sends a request.

### The `resources` links

The envelopes of a network, an eero, a profile, and the guest network carry a `resources` object that maps link names to host-relative paths. The following network envelope is abridged; the set of links varies:

```python
{
    "meta": {"code": 200},
    "data": {
        "url": "/2.2/networks/YOUR-NETWORK-ID",
        "name": "Home",
        "resources": {
            "eeros": "/2.2/networks/YOUR-NETWORK-ID/eeros",
            "devices": "/2.2/networks/YOUR-NETWORK-ID/devices",
            "settings": "/2.2/networks/YOUR-NETWORK-ID/settings",
            "guestnetwork": "/2.2/networks/YOUR-NETWORK-ID/guestnetwork",
            "routing": "/2.3/networks/YOUR-NETWORK-ID/routing",
        },
    },
}
```

Domain methods take an optional, keyword-only `parent=` argument. When you pass an envelope that you already hold, the method uses the link published on it instead of building the URL from a template. A link can carry a different API version from the default, as `routing` does above, and the SDK keeps that version. `EeroClient` passes its cached network, eero, and device envelopes automatically.

You can pass either the full envelope or its `data` object as `parent=`. The SDK never modifies the envelope. To resolve links yourself, use [`resolve_link()`](/reference/utilities/#resolve_link) and the other [URL and ID helpers](/reference/utilities/#url-and-id-helpers).

## Add types in your own code

eero-api has no model classes, and the `eero.models` module doesn't exist. `pydantic` is still a declared dependency of the package, but the SDK doesn't import it, and it isn't part of the public API.

To get static typing at your application boundary, convert the raw dictionaries into your own types:

```python title="typed_networks.py"
from typing import Any, TypedDict


class NetworkSummary(TypedDict):
    url: str
    name: str
    status: str


def to_network_summary(raw: dict[str, Any]) -> NetworkSummary:
    return {
        "url": raw["url"],
        "name": raw.get("name") or "",
        "status": raw.get("status") or "unknown",
    }
```

Keep the conversion in one module, so that an upstream field change affects one place in your code.

## Related

- [Exceptions](/reference/exceptions/): the classes raised for error responses, and their `envelope` and `error_code` attributes.
- [Networks](/guides/networks/#list-your-networks): list networks and get network IDs.
- [Migration guide](/project/migration/#1x-to-200-raw-responses): moving from the model classes of 1.x to raw dictionaries.
