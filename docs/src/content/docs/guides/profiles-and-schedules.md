---
title: Profiles and schedules
description: Group devices into Eero profiles, pause a profile's internet access on demand, and create, update and remove scheduled pauses and bedtimes with eero-api.
---

A **profile** groups devices that belong to one person, such as a child's phone, tablet and console. Pausing a profile pauses internet access for every device in it. A profile can also carry **scheduled pauses**, such as a school-night bedtime.

## List profiles

[`get_profiles()`](/reference/client/profiles/#get_profiles) returns the network's profiles, with `data` as a list. A profile record carries `name`, `url`, `paused` and `devices`, among other fields such as its `schedule` list. Its ID is the last segment of `url`.

```python title="list_profiles.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        profiles = (await client.get_profiles()).get("data") or []
        for profile in profiles:
            devices = profile.get("devices") or []
            state = "paused" if profile.get("paused") else "active"
            print(f"{id_from_url(profile['url']):<12} {profile.get('name'):<20} {state:<7} {len(devices)} devices")


asyncio.run(main())
```

`get_profiles()` and `get_profile(profile_id)` are cached and auto-discover a network. Pass `refresh_cache=True` to read the current state.

## Pause and resume a profile

[`pause_profile(profile_id, paused)`](/reference/client/profiles/#pause_profile) pauses or resumes every device in the profile. This example pauses a profile for 30 minutes and is guaranteed to resume it, even if the script is interrupted:

```python title="pause_profile.py"
import asyncio
from typing import Optional

from eero import EeroClient, id_from_url

PROFILE_NAME = "Kids"


async def find_profile_id(client: EeroClient, name: str) -> Optional[str]:
    profiles = (await client.get_profiles(refresh_cache=True)).get("data") or []
    for profile in profiles:
        if profile.get("name") == name:
            return id_from_url(profile["url"])
    return None


async def main() -> None:
    async with EeroClient() as client:
        profile_id = await find_profile_id(client, PROFILE_NAME)
        if profile_id is None:
            print(f"No profile named {PROFILE_NAME!r}")
            return

        await client.pause_profile(profile_id, True)
        print("Paused for 30 minutes.")
        try:
            await asyncio.sleep(30 * 60)
        finally:
            await client.pause_profile(profile_id, False)
            print("Resumed.")


asyncio.run(main())
```

`pause_profile()` logs a `WARNING` before it writes, because the side effects of profile writes are not fully characterised. The same applies to `rename_profile()` and `set_profile_devices()`. See [Logging and redaction](/guides/logging-and-redaction/#the-write-warning) if you want to filter it.

## Manage profiles

| Method | What it does |
|---|---|
| [`create_profile(name, *, devices=None, paused=None)`](/reference/client/profiles/#create_profile) | Create a profile, optionally with devices and an initial paused state |
| [`rename_profile(profile_id, name)`](/reference/client/profiles/#rename_profile) | Rename a profile |
| [`set_profile_devices(profile_id, device_urls)`](/reference/client/profiles/#set_profile_devices) | **Replace** the profile's devices with this list of device URLs |
| [`get_profile_devices(profile_id)`](/reference/client/profiles/#get_profile_devices) | Read the profile, including its devices |
| [`delete_profile(profile_id)`](/reference/client/profiles/#delete_profile) | Delete the profile. Its devices are not removed from the network |

`set_profile_devices()` replaces the whole assignment, so build the full list each time. The entries are device `url` values, as returned by `get_devices()`:

```python title="assign_devices.py"
import asyncio

from eero import EeroClient, id_from_url

PROFILE_NAME = "Kids"
NICKNAMES = {"Tablet", "Game console"}


async def main() -> None:
    async with EeroClient() as client:
        devices = (await client.get_devices()).get("data") or []
        device_urls = [d["url"] for d in devices if d.get("nickname") in NICKNAMES]

        profiles = (await client.get_profiles()).get("data") or []
        profile = next((p for p in profiles if p.get("name") == PROFILE_NAME), None)
        if profile is None:
            profile = (await client.create_profile(PROFILE_NAME)).get("data") or {}

        await client.set_profile_devices(id_from_url(profile["url"]), device_urls)
        print(f"{len(device_urls)} devices assigned to {PROFILE_NAME}")


asyncio.run(main())
```

Profile writes drop the affected profile and the cached profile list. `set_profile_devices()` also drops the cached device list and the cached entry of every device you name. A device you leave out of the new list keeps its own cached entry until it expires, so read it with `refresh_cache=True` if you need its new state at once.

## Scheduled pauses

A scheduled pause blocks a profile's internet access between two times on chosen days. The schedule methods that take a `network_id` need an explicit one or a preferred network: they do **not** auto-discover one. `update_schedule()` and `delete_schedule()` take no `network_id`; they locate the pause through its URL. Calling `get_networks()` once sets a preferred network.

### Read a profile's schedules

[`get_schedules(profile_id)`](/reference/client/schedule/#get_schedules) returns the profile's pauses in `data`, as a list. Each pause has `url`, `name`, `enabled`, `days`, `start` and `end`. There is no separate ID: a pause is identified by its `url`.

```python title="show_schedules.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        for profile in (await client.get_profiles()).get("data") or []:
            schedules = (await client.get_schedules(id_from_url(profile["url"]))).get("data") or []
            for pause in schedules:
                days = ", ".join(pause.get("days") or [])
                state = "on" if pause.get("enabled") else "off"
                print(f"{profile.get('name')}: {pause.get('name')} {pause.get('start')}-{pause.get('end')} [{days}] {state}")


asyncio.run(main())
```

### Create a schedule

[`create_schedule()`](/reference/client/schedule/#create_schedule) takes keyword arguments:

- `name`: a label.
- `days`: a list of day names, such as `["Monday", "Tuesday"]`. Any case is accepted; the SDK sends the capitalised names the API requires.
- `start` and `end`: times as `HH:MM`, for example `"21:00"` and `"07:00"`.
- `enabled`: defaults to `True`.

```python title="school_nights.py"
import asyncio

from eero import EeroClient, id_from_url

PROFILE_NAME = "Kids"
SCHOOL_NIGHTS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        profiles = (await client.get_profiles()).get("data") or []
        profile = next((p for p in profiles if p.get("name") == PROFILE_NAME), None)
        if profile is None:
            print(f"No profile named {PROFILE_NAME!r}")
            return
        profile_id = id_from_url(profile["url"])

        existing = (await client.get_schedules(profile_id)).get("data") or []
        if any(p.get("name") == "School nights" for p in existing):
            print("Schedule already exists; nothing to do.")
            return

        await client.create_schedule(
            profile_id,
            name="School nights",
            days=SCHOOL_NIGHTS,
            start="21:00",
            end="07:00",
        )
        print("Created.")


asyncio.run(main())
```

Every create call adds a new pause. Running the same create twice gives you two identical pauses, which is why the example checks first.

:::caution[The create response is the profile, not the pause]
`create_schedule()` and `update_schedule()` return the **whole profile** envelope. To find the new pause, read `data["schedule"]` from that response, or call `get_schedules()` again. Never pass the create response to `delete_schedule()`: the SDK refuses it, because its `url` is the profile's.
:::

### Bedtime shortcuts

These create a pause in one call. Like `create_schedule()`, each call creates a **new** pause.

| Method | Days |
|---|---|
| [`set_weekday_bedtime(profile_id, start_time, end_time)`](/reference/client/schedule/#set_weekday_bedtime) | Monday to Friday |
| [`set_weekend_bedtime(profile_id, start_time, end_time)`](/reference/client/schedule/#set_weekend_bedtime) | Saturday and Sunday |
| [`enable_bedtime(profile_id, start_time, end_time, days=None)`](/reference/client/schedule/#enable_bedtime) | The days you pass |

### Update and delete

[`update_schedule(schedule, ...)`](/reference/client/schedule/#update_schedule) and [`delete_schedule(schedule)`](/reference/client/schedule/#delete_schedule) take the pause itself: an element from `get_schedules()`, or its `url`. A bare ID is rejected, because a pause can only be located through its URL.

```python title="toggle_schedule.py"
import asyncio

from eero import EeroClient

PROFILE_ID = "YOUR-PROFILE-ID"   # from get_profiles(), as shown above


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()   # sets the preferred network
        schedules = (await client.get_schedules(PROFILE_ID)).get("data") or []
        for pause in schedules:
            if pause.get("name") == "School nights" and pause.get("enabled"):
                await client.update_schedule(pause, enabled=False)   # other fields are kept
                print("Disabled for tonight.")


asyncio.run(main())
```

`update_schedule()` changes only the fields you pass. The API itself replaces the whole pause on every update, so the SDK re-reads the pause, merges your changes and writes all five fields. That read-merge-write is not atomic: an edit made in the app at the same moment can be overwritten. Do not retry a failed update.

To remove every pause from a profile, call [`clear_profile_schedule(profile_id)`](/reference/client/schedule/#clear_profile_schedule). It returns the list of individual delete responses.

## Content filters and blocked applications

Per-profile filtering is handled by the DNS-policy methods:

- [`get_profile_dns_policies(profile_id)`](/reference/client/dns-policies/#get_profile_dns_policies) reads a profile's DNS-policy settings.
- [`set_profile_content_filters(profile_id, filters)`](/reference/client/dns-policies/#set_profile_content_filters) sets content-category filters from a mapping of flag names to booleans.
- [`set_profile_blocked_applications(profile_id, applications)`](/reference/client/dns-policies/#set_profile_blocked_applications) sets the applications blocked for a profile.

These need an explicit or preferred network, and the writes are not verified against a live network. Content filtering is an Eero Plus feature: without a subscription, a write can raise `EeroPremiumRequiredException`, or return 200 and change nothing. It applies only when the network's DNS-policy subsystem is enabled (`data.premium_dns.dns_policies_enabled` on the network resource). Read the current settings first, send only the flags that differ, and read back afterwards. The [`dns-policies` reference](/reference/client/dns-policies/) has the details for each method.
