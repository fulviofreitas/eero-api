---
title: Low-level API
description: Use EeroAPI, the low-level eero-api client with 38 domain attributes, explicit network IDs, and no cache; learn its argument order, share an aiohttp session, and call endpoints that the SDK doesn't wrap.
---

Use `EeroAPI` when you want every call to name its network explicitly, reach the API without a cache, or call an endpoint that the SDK doesn't wrap.

`EeroAPI` is the layer that `EeroClient` is built on. It exposes the Eero cloud API as 38 _domain objects_, such as `api.networks`, `api.devices`, and `api.dns`, and adds nothing on top: no cache, no preferred network, and no automatic network discovery.

## When to use it

Use `EeroClient` unless you have a specific reason not to. Choose `EeroAPI` in these cases:

- You manage several networks and always know which one you mean, so a preferred network only adds risk.
- You run your own cache or scheduler and want every call to reach the API.
- You want your code structure to match the API's own resources.
- You need a domain method or transport feature that `EeroClient` doesn't wrap.

| | `EeroClient` | `EeroAPI` |
|---|---|---|
| `network_id` | Optional: explicit, preferred, or discovered automatically | **Required** on every network-scoped call |
| Read cache | Yes, for `cache_timeout` seconds | No |
| `get_networks()` | Merges owned and administered networks | Returns the `/networks` response exactly as sent |
| Methods | Flat: `client.get_devices()` | Grouped: `api.devices.get_devices(...)` |
| Responses | Raw JSON envelope | Raw JSON envelope |

Both clients store credentials the same way. With the same `use_keyring` and `cookie_file` settings, `EeroAPI` loads a session token that `EeroClient` saved, and the reverse.

## A first program

Before you begin, log in once with `EeroClient`, as the [quick start](/getting-started/quick-start/) shows. The following program lists each network that the account owns and counts its eeros (access points):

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

`api.networks.get_networks()` lists only the networks that the account owns. The account record lists the networks that the account administers through an invitation; read it with [`api.account.get_account()`](/reference/domains/account/#get_account). `EeroClient.get_networks()` merges the two lists for you.

`EeroAPI` has the same `login()`, `verify()`, and `logout()` methods as `EeroClient`. The rest of the authentication API, such as `set_session_token()`, is on [`api.auth`](/reference/domains/auth/). For the login flow, see [Authentication](/configuration/authentication/).

## Domain attributes

Each domain attribute is an object with the methods for one area of the API. Commonly used attributes include the following:

- [`api.networks`](/reference/domains/networks/): networks, the guest network, speed tests, and network reboots.
- [`api.devices`](/reference/domains/devices/): devices.
- [`api.eeros`](/reference/domains/eeros/): eeros.
- [`api.profiles`](/reference/domains/profiles/): profiles.
- [`api.schedule`](/reference/domains/schedule/): scheduled pauses.
- [`api.dns`](/reference/domains/dns/): DNS settings.
- [`api.sqm`](/reference/domains/sqm/): Smart Queue Management (SQM).
- [`api.security`](/reference/domains/security/): security and IPv6 toggles.
- [`api.auth`](/reference/domains/auth/): authentication and the session token.

For all 38 attributes and their method counts, see [Domain attributes](/reference/eero-api/#domain-attributes). The attributes exist as soon as you construct the object, but requests work only after you enter it with `async with`.

## Argument order differs from `EeroClient`

On a domain object, `network_id` is a **required** argument and usually comes **first**. On `EeroClient`, `network_id` is optional and, on setters, usually comes **after** the value. For example, the same SQM write looks like this on each client:

- `EeroClient`: `await client.set_sqm(True, network_id=network_id)`
- `EeroAPI`: `await api.sqm.set_sqm(network_id, True)`

The following program uses the `EeroAPI` order in a read-compare-write:

```python title="sqm_low_level.py"
import asyncio

from eero import EeroAPI

NETWORK_ID = "YOUR-NETWORK-ID"


async def main() -> None:
    async with EeroAPI() as api:
        current = ((await api.sqm.get_sqm_settings(NETWORK_ID)).get("data") or {}).get("sqm")
        if current is True:
            print("SQM already on.")
            return
        await api.sqm.set_sqm(NETWORK_ID, True)  # network_id first, then the value


asyncio.run(main())
```

Use keyword arguments where the signature allows them, and check the domain reference pages for the exact order. For details, see [`network_id` is required](/reference/eero-api/#network_id-is-required).

Some domain methods take an optional keyword-only `parent=` argument: the response of the resource that owns the one you are addressing, such as a network response from `get_network()`. The SDK uses it to find the sub-resource's link without an extra request. You can always omit it.

## Every call goes to the API

`EeroAPI` has no cache, so every call sends a request. To stay under the rate limit, fetch a list once and reuse it instead of fetching it in a loop. For details, see [Rate limits](/guides/error-handling/#rate-limits).

The write rules for `EeroClient` apply here too:

- DNS, DHCP, and MLO mode writes restart every eero, and several other settings writes might.
- HTTP 200 means that the API accepted the request, not that the change applied.

For details, see [Network settings](/guides/network-settings/).

## Share an HTTP session

Like `EeroClient`, `EeroAPI` creates and closes its own `aiohttp.ClientSession` by default. To share a connection pool, pass your own session. The SDK never closes a session that you pass in.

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

The SDK never writes the session token to the session's cookie jar, so your other requests on the same session don't carry it.

## Calling an endpoint the SDK does not wrap

Every domain object inherits four transport methods: `get()`, `post()`, `put()`, and `delete()`. Use them only for an endpoint that has no domain method yet. When a domain method exists, use the domain method.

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

The transport methods behave as follows:

- **URLs:** a relative URL resolves against the API base URL. The SDK uses an absolute URL as given.
- **Session token:** the SDK doesn't attach the session token automatically. Pass it as `auth_token=`; get it with [`api.auth.get_auth_token()`](/reference/domains/auth/#get_auth_token). The SDK sends the token only to the Eero API host and withholds it from any other host.
- **Other arguments:** the SDK passes other keyword arguments to `aiohttp`, such as `params=`, `json=`, and `timeout=`. A `headers=` value that sets `X-User-Token`, `Cookie`, or `Authorization`, or `allow_redirects=True`, raises `EeroValidationException`. The SDK never follows redirects.
- **Responses and errors:** these work as they do for domain methods. You get the raw envelope, and errors raise the usual [exceptions](/guides/error-handling/).

For the full rules, see [Inherited transport methods](/reference/eero-api/#inherited-transport-methods).

:::caution[Raw writes have no safeguards]
A raw `put()` or `post()` gets none of the safeguards of the domain methods: no argument validation, no write warning, and no knowledge of whether the endpoint restarts the mesh. The API also accepts unknown fields with HTTP 200 and ignores them. Always read the value back after a raw write.
:::

## Related

- [`EeroAPI` reference](/reference/eero-api/): the constructor, own members, and every domain attribute.
- [Network targeting and caching](/guides/targeting-and-caching/): what `EeroClient` adds on top of `EeroAPI`.
- [Raw response format](/reference/raw-responses/): the envelope that every method returns.
