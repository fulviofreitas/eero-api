---
title: FAQ
description: Direct answers to common questions about eero-api, including supported Python versions, async use, choosing between EeroClient and EeroAPI, session storage, rate limits, network selection, and which writes restart the mesh.
---

Each answer starts with the short answer, followed by details and a link to the full documentation. For error messages and failures, see [Troubleshooting](/troubleshooting/).

## General

### Is eero-api an official Eero or Amazon library?

No. `eero-api` is an unofficial, community-maintained project. Eero and Amazon don't endorse, support, or have any affiliation with it. The cloud API that it uses is undocumented and can change without notice.

### Which Python versions does eero-api support?

Python 3.12 and later. The package declares support for Python 3.12, 3.13, and 3.14.

### How do I check which version is installed?

Read `eero.__version__`:

```bash
python -c "import eero; print(eero.__version__)"
```

### Is there a command-line tool?

Not in this package. The [`eeroctl` command-line tool](https://github.com/fulviofreitas/eeroctl) is built on `eero-api`. For the related projects, see the [Introduction](/getting-started/introduction/).

### Can I use eero-api without async?

No, the SDK is async only. In a synchronous script, put your calls in an `async def main()` function and run it with `asyncio.run(main())`. In Jupyter or IPython, you can use `await` directly in a cell. See the [Quick start](/getting-started/quick-start/).

```python
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        networks = await client.get_networks()
        print(networks["meta"])


asyncio.run(main())
```

### Should I use EeroClient or EeroAPI?

Use `EeroClient` for most tasks. It adds a read cache, a preferred network, and network auto-discovery, and its `get_networks()` includes networks that you administer as an invited admin. Choose `EeroAPI` only if you want every call to reach the API and you always pass `network_id` yourself. See [Low-level EeroAPI](/guides/low-level-api/).

## Authentication and storage

### How do I log in?

Call `login()` with your email address or phone number, then call `verify()` with the verification code that Eero sends you. The SDK saves the session token, so later runs don't need to log in until the session expires. See [Authentication](/configuration/authentication/).

### Where does eero-api store my session token?

By default, in the operating system keyring, under the service `eero-api` and the account `auth-tokens`.

- To add a credential file as a fallback, pass `cookie_file=`. The SDK writes the file with mode `0600` and uses it only when the keyring doesn't keep the session token.
- To use only the file, pass `use_keyring=False` with `cookie_file=`.

The SDK stores only the session token. It doesn't store your email address or phone number. See [Session persistence](/configuration/session-persistence/).

### Can I use eero-api in CI or a container?

Yes. Use one of these methods:

- Mount a credential file and pass `cookie_file=`.
- Store the session token as a secret, and pass it to `set_session_token("YOUR-SESSION-TOKEN")` inside the client context.

See [Authentication](/configuration/authentication/).

### Can I use an account that signs in with Amazon?

Not directly. Create a standard Eero account, invite it as an admin of your network from the Eero app, and log in with that account. See [Authentication](/configuration/authentication/).

## Using the API

### Why do methods return dictionaries instead of objects?

Every method returns the API's JSON response unchanged, as `{"meta": {...}, "data": ...}`. The API is undocumented and changes over time, so the SDK doesn't reshape responses, and your code sees exactly what the cloud sent. Read fields with `.get()`, and print a response to see what your network returns. See [Raw response format](/reference/raw-responses/).

### Which network does a call act on?

The `network_id` that you pass. If you don't pass one, `EeroClient` uses the preferred network, which `get_networks()` sets to your first network. A few methods, such as `get_devices()`, discover a network by themselves. Most methods don't, and raise an exception when no network is available. See [Network ID resolution](/reference/eero-client/#network-id-resolution).

### Why is my data out of date?

`EeroClient` caches account, network, eero, device, and profile reads for 60 seconds by default. To read the current state, pass `refresh_cache=True`, or lower `cache_timeout`. Writes through the same client invalidate the data they change. See [Network targeting and caching](/guides/targeting-and-caching/).

### What is the rate limit?

The limit isn't published. Plan for about 100 requests a minute per account. When you exceed it, the SDK raises `EeroRateLimitException` and doesn't retry. See [Error handling](/guides/error-handling/).

### Does the SDK retry failed requests?

No, not data requests in version 8.5.3. The `get_retries` option applies only to authentication requests, and the SDK never retries a write or a rate-limited request. Retry reads in your own code. See [Error handling](/guides/error-handling/).

### How do I call an endpoint that the SDK doesn't wrap?

Use the transport methods that every domain object inherits: `get()`, `post()`, `put()`, and `delete()`. Pass the session token explicitly with `auth_token=`. See [Inherited transport methods](/reference/eero-api/#inherited-transport-methods).

## Writes

### Which writes restart my network?

These writes restart eeros:

- **Every DNS write** restarts every eero.
- **`set_dhcp()`** restarts every eero, with an outage of about eight minutes.
- **`set_mlo_mode()`** restarts every eero. In a test on one network, internet access was down for about one minute.
- **`reboot_network()`** and **firmware updates** restart every eero.
- **`reboot_eero()`** restarts one eero.
- **Writes tagged "may restart mesh"**, including most security and IPv6 settings and some DHCP and WAN settings, might restart every eero. Their effect isn't confirmed.

The method reference pages tag each of these methods. See [Network settings](/guides/network-settings/).

### Why does a write return success when nothing changed?

A 200 response means the API accepted the request. It doesn't prove that the change was applied, and the API returns 200 even for fields that it ignores. Read the value back after every write. See [Network settings](/guides/network-settings/).

### Why does the SDK log a warning before some writes?

The warning marks writes whose side effects aren't fully confirmed on a live network, or that are confirmed to restart every eero. The message says which. It reminds you to read the current value first, skip the write when nothing would change, and never retry in a loop. See [Logging and redaction](/guides/logging-and-redaction/).

### How do I pause a device or a group of devices?

Use `pause_device()` for one device. For a group, put the devices in a profile and use `pause_profile()`. For recurring pauses, such as bedtimes, add a schedule to the profile. See [Devices](/guides/devices/) and [Profiles and schedules](/guides/profiles-and-schedules/).

### Do content filters work?

Partly verified. In a test on 2026-12-30 on one network with Eero Plus, `set_profile_content_filters()` stored all ten flags correctly. Actual blocking was confirmed only for `block_streaming_content`. The SDK's other filtering writes, such as `set_profile_blocked_applications()`, aren't verified against a live network. Content filtering is an Eero Plus feature. Without a subscription, a write can raise `EeroPremiumRequiredException`, or return 200 and change nothing, so always read the value back. See [Profiles and schedules](/guides/profiles-and-schedules/).
