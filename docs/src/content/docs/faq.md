---
title: FAQ
description: Answers to common questions about eero-api, including whether it is official, sync use, which client to choose, where the session is stored, rate limits, network selection, response formats and which writes restart the mesh.
---

## General

### Is this an official Eero or Amazon library?

No. eero-api is an unofficial, community-maintained project and is not affiliated with, endorsed by or supported by Eero or Amazon. The cloud API it talks to is undocumented and may change without notice.

### Which Python versions are supported?

Python 3.12 and later. The package declares support for 3.12, 3.13 and 3.14.

### Is there a command-line tool?

Not in this package. The [`eeroctl`](https://github.com/fulviofreitas/eeroctl) CLI is built on eero-api. See the ecosystem table in the [Introduction](/getting-started/introduction/).

### Can I use it without `async`?

The SDK is async only. In a synchronous script, put your calls in an `async def main()` and run it with `asyncio.run(main())`. In Jupyter or IPython you can use `await` directly in a cell. See the [Quick start](/getting-started/quick-start/).

### Should I use `EeroClient` or `EeroAPI`?

Use `EeroClient`. It adds a read cache, a preferred network and network auto-discovery, and it merges the networks you administer into `get_networks()`. Choose `EeroAPI` only if you want every call to reach the API and always pass `network_id` yourself. See [Low-level API](/guides/low-level-api/#when-to-use-it).

## Authentication and storage

### How do I log in?

Call `login()` with your email address or phone number, then `verify()` with the code Eero sends you. The session is then saved, so later runs need no login until the session expires. See [Authentication](/configuration/authentication/).

### Where is my session stored?

By default, in the operating system's keyring, under the service `eero-api` and the account `auth-tokens`. Pass `cookie_file=` to add a file (mode 0600) as a fallback, used only when the keyring does not keep the token, or `use_keyring=False` with `cookie_file=` to use only the file. Only the session token is stored; your email address or phone number is not. See [Session persistence](/configuration/session-persistence/).

### Can I use it in CI or a container?

Yes. Either mount a credential file and pass `cookie_file=`, or seed a session from a secret with `set_session_token("YOUR-SESSION-TOKEN")` inside the client context. See [Non-interactive use and CI](/configuration/authentication/#non-interactive-use-and-ci).

### My account uses Sign in with Amazon. Can I use the SDK?

Not with that account directly. Create a standard Eero account, invite it as an admin of your network from the Eero app, and log in with it. See [Accounts that sign in with Amazon](/configuration/authentication/#accounts-that-sign-in-with-amazon).

## Using the API

### Why do methods return dictionaries instead of objects?

Every method returns the API's JSON response unchanged, as `{"meta": {...}, "data": ...}`. The API is undocumented and changes over time, so the SDK does not reshape it: your code sees exactly what the cloud sent. Read fields with `.get()`, and print a response to see what your network returns.

### Which network does a call act on?

The `network_id` you pass. Otherwise the preferred network, which `get_networks()` sets to your first network. A few methods, such as `get_devices()`, discover a network by themselves; most do not and raise without one. See [Network targeting and caching](/guides/targeting-and-caching/).

### Why is my data stale?

`EeroClient` caches account, network, eero, device and profile reads for 60 seconds by default. Pass `refresh_cache=True` to read the current state, or change `cache_timeout`. Writes through the same client invalidate what they change. See [The read cache](/guides/targeting-and-caching/#the-read-cache).

### What is the rate limit?

It is not published. Plan for roughly 100 requests a minute per account. The SDK raises `EeroRateLimitException` when you hit it and does not retry by itself. See [Rate limits](/guides/error-handling/#rate-limits).

### Does the SDK retry failed requests?

Not data requests, in version 8.5.3. The `get_retries` option currently applies only to authentication requests, and no write or rate-limited request is ever retried. Retry reads in your own code. See [Retrying reads](/guides/error-handling/#retrying-reads).

## Writes

### Which writes restart my network?

- **Every DNS write** restarts every eero.
- **DHCP writes** restart every eero, with an outage of about eight minutes.
- **`reboot_network()`** and **firmware updates** restart every eero.
- **`reboot_eero()`** restarts one eero.
- The **security and IPv6 toggles**, and some DHCP and WAN settings, **may** restart every eero; their effect has not been confirmed.

See [Network settings](/guides/network-settings/).

### Why does a write return success when nothing changed?

A 200 means the API accepted the request. It does not prove the change applied, and the API answers 200 even for fields it ignores. Read back after every write. See [The safe write pattern](/guides/network-settings/#the-safe-write-pattern).

### Why does the SDK log a warning before some writes?

The warning marks writes whose side effects have not been fully confirmed on a live network. It reminds you to read first, skip the write when nothing would change, and never retry in a loop. See [The write warning](/guides/logging-and-redaction/#the-write-warning).

### Can I pause a device or a group of devices?

Yes. Use `pause_device()` for one device, or put devices in a profile and use `pause_profile()`. For recurring pauses such as bedtimes, add a schedule to the profile. See [Devices](/guides/devices/#pause-internet-access) and [Profiles and schedules](/guides/profiles-and-schedules/).

### Do content filters work?

Content filtering is an Eero Plus feature, and the SDK's content-filter writes are not verified against a live network. Without a subscription, a write can raise `EeroPremiumRequiredException` or return 200 and change nothing, so always read back. See [Content filters and blocked applications](/guides/profiles-and-schedules/#content-filters-and-blocked-applications).
