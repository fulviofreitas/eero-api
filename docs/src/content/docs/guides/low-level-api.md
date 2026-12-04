---
title: Low-level API
description: When and how to use EeroAPI, the low-level eero-api client with 38 domain attributes, explicit network IDs and no cache, including argument order, sharing an aiohttp session and calling unwrapped endpoints.
---

`EeroAPI` is the layer `EeroClient` is built on. It exposes the Eero cloud API as 38 **domain objects**, such as `api.networks`, `api.devices` and `api.dns`, and adds nothing on top: no cache, no preferred network, no auto-discovery.

## When to use it

Use `EeroClient` unless you have a reason not to. Choose `EeroAPI` when:

- you manage several networks and always know which one you mean, so a preferred network is only a source of mistakes
- you run your own cache or scheduler and want every call to reach the API
- you want the call structure to mirror the API's own resources
- you need a domain method or transport feature that `EeroClient` does not wrap.

| | `EeroClient` | `EeroAPI` |
|---|---|---|
| `network_id` | Optional: explicit, preferred, or auto-discovered | **Required** on every network-scoped call |
| Read cache | Yes, `cache_timeout` seconds | No |
| `get_networks()` | Merges owned and administered networks | Returns `/networks` exactly as sent |
| Methods | Flat: `client.get_devices()` | Grouped: `api.devices.get_devices(...)` |
| Responses | Raw JSON envelope | Raw JSON envelope |

Both store credentials the same way, so a session saved by one is loaded by the other with the same `use_keyring` and `cookie_file` settings.

## A first program

```python title="low_level.py"
import asyncio

from eero import EeroAPI, id_from_url


async def main() -> None:
    async with EeroAPI() as api:
        if not api.is_authenticated:
            print("No stored session. Log in first; see the Authentication page.")
            return

        response = await api.networks.get_networks()
        data = response.get("data") or {}
        networks = data if isinstance(data, list) else data.get("networks") or data.get("data") or []
        if isinstance(networks, dict):
            networks = networks.get("data") or []

        for network in networks:
            network_id = id_from_url(network["url"])
            eeros = (await api.eeros.get_eeros(network_id)).get("data") or []
            print(f"{network.get('name')}: {len(eeros)} eeros")


asyncio.run(main())
```

`api.networks.get_networks()` lists only the networks the account owns. Networks it administers through an invitation are on the account record, which you can read with [`api.account.get_account()`](/reference/domains/account/#get_account). `EeroClient.get_networks()` merges the two for you.

`EeroAPI` has the same `login()`, `verify()` and `logout()` methods as `EeroClient`. The rest of the authentication API, such as `set_session_token()`, is on `api.auth`. See [Authentication](/configuration/authentication/).

## Domain attributes

Each attribute is an object with the methods for one area of the API. A few of the 38:

| Attribute | Area |
|---|---|
| [`api.networks`](/reference/domains/networks/) | Networks, guest network, speed tests, reboot |
| [`api.devices`](/reference/domains/devices/) | Devices |
| [`api.eeros`](/reference/domains/eeros/) | Eero nodes |
| [`api.profiles`](/reference/domains/profiles/) | Profiles |
| [`api.schedule`](/reference/domains/schedule/) | Scheduled pauses |
| [`api.dns`](/reference/domains/dns/) | DNS settings |
| [`api.sqm`](/reference/domains/sqm/) | SQM |
| [`api.security`](/reference/domains/security/) | Security and IPv6 toggles |
| [`api.auth`](/reference/domains/auth/) | Authentication and the session token |

The full list, with method counts, is in the [EeroAPI reference](/reference/eero-api/#domain-attributes). The attributes exist as soon as the object is constructed, but requests work only after entering it with `async with`.

## Argument order differs from `EeroClient`

On a domain object, `network_id` is a **required** argument and usually comes **first**. On `EeroClient`, it is optional and, on setters, usually comes **after** the value. The same operation therefore looks different:

```python
# EeroClient: the value first, network_id as a trailing keyword
await client.set_sqm(True, network_id=network_id)

# EeroAPI: network_id first, then the value
await api.sqm.set_sqm(network_id, True)
```

Use keyword arguments where the signature allows them, and check the [domain reference pages](/reference/eero-api/#domain-attributes) for the exact order. See also [`network_id` is required](/reference/eero-api/#network_id-is-required).

Some domain methods take an optional keyword-only `parent=` argument: the envelope of the resource that owns the one you are addressing, such as a network envelope from `get_network()`. The SDK uses it to find the sub-resource's link without an extra request. You can always leave it out.

## Everything goes to the API

`EeroAPI` has no cache, so every call is a request. Keep the rate limit in mind: fetch a list once and reuse it rather than calling it in a loop. See [Rate limits](/guides/error-handling/#rate-limits).

The same write rules apply as with `EeroClient`. DNS and DHCP writes restart every eero, several other settings writes may, and a 200 means accepted, not applied. See [Network settings](/guides/network-settings/).

## Sharing an HTTP session

Like `EeroClient`, `EeroAPI` creates and closes its own `aiohttp.ClientSession` by default. Pass your own to share a connection pool. The SDK never closes a session you pass in.

```python title="shared_session_api.py"
import asyncio

import aiohttp

from eero import EeroAPI


async def main() -> None:
    async with aiohttp.ClientSession() as http:
        async with EeroAPI(session=http) as api:
            account = await api.account.get_account()
            print(sorted((account.get("data") or {}).keys()))
        # `http` is still open here.


asyncio.run(main())
```

The session token is never written to the session's cookie jar, so your other requests on the same session do not carry it.

## Calling an endpoint the SDK does not wrap

Every domain object inherits transport methods: `get()`, `post()`, `put()` and `delete()`. They are escape hatches for an endpoint that has no domain method yet. Prefer a domain method whenever one exists.

```python title="raw_get.py"
import asyncio

from eero import EeroAPI, id_from_url


async def main() -> None:
    async with EeroAPI() as api:
        data = (await api.networks.get_networks()).get("data") or {}
        networks = data if isinstance(data, list) else data.get("networks") or data.get("data") or []
        if isinstance(networks, dict):
            networks = networks.get("data") or []
        if not networks:
            return
        network_id = id_from_url(networks[0]["url"])

        token = await api.auth.get_auth_token()
        raw = await api.networks.get(f"networks/{network_id}", auth_token=token)
        print(raw.get("meta"))


asyncio.run(main())
```

How the transport methods behave:

- A relative URL resolves against the API base. An absolute HTTPS URL is used as given.
- The session token is **not** attached automatically. Pass `auth_token=`. The SDK sends it only to the Eero API host and withholds it from any other host.
- Other keyword arguments go to `aiohttp`, for example `params=`, `json=` and `timeout=`. You cannot set credential headers yourself, and redirects are never followed.
- Responses and errors work as for domain methods: you get the raw envelope, and errors raise the usual [exceptions](/guides/error-handling/).

The full rules are under [Inherited transport methods](/reference/eero-api/#inherited-transport-methods).

:::caution
A raw `put()` or `post()` gets none of the safeguards of the domain methods: no argument validation, no write warning, and no knowledge of whether the endpoint restarts the mesh. The API also accepts unknown fields with a 200 and ignores them. Always read back after a raw write.
:::
