---
title: Profiles and schedules
description: Group devices into Eero profiles, pause a profile's internet access on demand, create, update, and delete scheduled pauses and bedtimes, and set per-profile content filters with eero-api.
---

Group a person's devices into a profile, pause the profile's internet access on demand, and set scheduled pauses such as a school-night bedtime.

A _profile_ groups the devices that belong to one person, such as a child's phone, tablet, and game console. Pausing a profile pauses internet access for every device in it. A _scheduled pause_ blocks a profile's internet access between two times on the days that you choose.

## List profiles

[`get_profiles()`](/reference/client/profiles/#get_profiles) returns the network's profiles. In this response, `data` is a list. Each profile record includes `name`, `url`, `paused`, `devices`, and other fields, such as its `schedule` list. The profile ID is the last segment of `url`.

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

`get_profiles()` and [`get_profile(profile_id)`](/reference/client/profiles/#get_profile) are cached, and they discover a network automatically. To read the current state, pass `refresh_cache=True`.

## Pause and resume a profile

[`pause_profile(profile_id, paused)`](/reference/client/profiles/#pause_profile) pauses or resumes every device in the profile.

The following example pauses a profile for 30 minutes and always resumes it, even if the script is interrupted:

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

`pause_profile()`, `rename_profile()`, and `set_profile_devices()` log a `WARNING` before they write, because the side effects of profile writes aren't fully characterized. To filter the warning, see [The write warning](/guides/logging-and-redaction/#the-write-warning).

## Manage profiles

- [`create_profile(name, *, devices=None, paused=None)`](/reference/client/profiles/#create_profile) creates a profile. Optionally, it adds devices and sets an initial paused state.
- [`rename_profile(profile_id, name)`](/reference/client/profiles/#rename_profile) renames a profile.
- [`set_profile_devices(profile_id, device_urls)`](/reference/client/profiles/#set_profile_devices) **replaces** the profile's devices with the list of device URLs that you pass.
- [`get_profile_devices(profile_id)`](/reference/client/profiles/#get_profile_devices) reads the profile, including its devices.
- [`delete_profile(profile_id)`](/reference/client/profiles/#delete_profile) deletes the profile. Its devices stay on the network.

Because `set_profile_devices()` replaces the whole assignment, build the full list every time. Each entry is a device `url` as returned by `get_devices()`:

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

Profile writes drop the cache entries for the affected profile and for the profile list. `set_profile_devices()` also drops the cached device list and the cache entry of every device that you name. A device that you leave out of the new list keeps its own cache entry until the entry expires. To see that device's new state immediately, read it with `refresh_cache=True`.

## Scheduled pauses

Schedule methods that take a `network_id` need an explicit one or a preferred network; they don't discover a network automatically. Calling `get_networks()` once sets a preferred network. `update_schedule()` and `delete_schedule()` take no `network_id`, because they find the scheduled pause through its URL.

### Read a profile's scheduled pauses

[`get_schedules(profile_id)`](/reference/client/schedule/#get_schedules) returns the profile's scheduled pauses as a list in `data`. Each scheduled pause has `url`, `name`, `enabled`, `days`, `start`, and `end`. There is no separate ID: the `url` identifies the scheduled pause.

```python title="show_schedules.py"
import asyncio

from eero import EeroClient, id_from_url


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        for profile in (await client.get_profiles()).get("data") or []:
            schedules = (await client.get_schedules(id_from_url(profile["url"]))).get("data") or []
            for pause in schedules:
                days = ", ".join(pause.get("days") or [])
                state = "on" if pause.get("enabled") else "off"
                print(f"{profile.get('name')}: {pause.get('name')} {pause.get('start')}-{pause.get('end')} [{days}] {state}")


asyncio.run(main())
```

### Create a scheduled pause

[`create_schedule()`](/reference/client/schedule/#create_schedule) takes the profile ID and these keyword arguments:

- `name`: a label.
- `days`: a list of day names, such as `["Monday", "Tuesday"]`. The SDK accepts any case and sends the capitalized names that the API requires.
- `start` and `end`: times in `HH:MM` format, such as `"21:00"` and `"07:00"`.
- `enabled`: optional. The default is `True`.

Every call creates a new scheduled pause. If you run the same create twice, you get two identical scheduled pauses, so check for an existing one first:

```python title="school_nights.py"
import asyncio

from eero import EeroClient, id_from_url

PROFILE_NAME = "Kids"
SCHOOL_NIGHTS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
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

:::caution[The create response is the profile, not the scheduled pause]
`create_schedule()` and `update_schedule()` return the **whole profile** response. To find the new scheduled pause, read `data["schedule"]` from that response, or call `get_schedules()` again. Never pass the create response to `delete_schedule()`. Its `url` is the profile's URL, so the SDK refuses it.
:::

### Create a bedtime

The following shortcuts create a scheduled pause in one call. Like `create_schedule()`, each call creates a **new** scheduled pause.

- [`set_weekday_bedtime(profile_id, start_time, end_time)`](/reference/client/schedule/#set_weekday_bedtime) creates a pause for Monday through Friday.
- [`set_weekend_bedtime(profile_id, start_time, end_time)`](/reference/client/schedule/#set_weekend_bedtime) creates a pause for Saturday and Sunday.
- [`enable_bedtime(profile_id, start_time, end_time, days=None)`](/reference/client/schedule/#enable_bedtime) creates a pause for the days that you pass.

### Update or delete a scheduled pause

[`update_schedule(schedule, ...)`](/reference/client/schedule/#update_schedule) and [`delete_schedule(schedule)`](/reference/client/schedule/#delete_schedule) take the scheduled pause itself: an element from `get_schedules()`, or its `url`. They reject a bare ID, because the API locates a scheduled pause only through its URL.

```python title="toggle_schedule.py"
import asyncio

from eero import EeroClient

PROFILE_ID = "YOUR-PROFILE-ID"  # from get_profiles()


async def main() -> None:
    async with EeroClient() as client:
        await client.get_networks()  # sets the preferred network
        schedules = (await client.get_schedules(PROFILE_ID)).get("data") or []
        for pause in schedules:
            if pause.get("name") == "School nights" and pause.get("enabled"):
                await client.update_schedule(pause, enabled=False)  # keeps the other fields
                print("Disabled for tonight.")


asyncio.run(main())
```

`update_schedule()` changes only the fields that you pass. The API replaces the whole scheduled pause on every update, so the SDK reads the scheduled pause again, merges your changes, and writes all five fields. That read-merge-write isn't atomic: a change made in the Eero app at the same moment can be overwritten. Don't retry a failed update.

To remove every scheduled pause from a profile, call [`clear_profile_schedule(profile_id)`](/reference/client/schedule/#clear_profile_schedule). It returns a list of the individual delete responses.

## Content filters and blocked applications

The DNS-policy methods control filtering for each profile:

- [`get_profile_dns_policies(profile_id)`](/reference/client/dns-policies/#get_profile_dns_policies) reads a profile's DNS-policy settings.
- [`set_profile_content_filters(profile_id, filters)`](/reference/client/dns-policies/#set_profile_content_filters) sets content-category filters from a mapping of flag names to booleans.
- [`set_profile_blocked_applications(profile_id, applications)`](/reference/client/dns-policies/#set_profile_blocked_applications) sets the applications that are blocked for a profile.

These methods need an explicit `network_id` or a preferred network. `set_profile_content_filters()` is verified by read-back on one network with Eero Plus: all ten flags were stored correctly, but actual blocking was confirmed only for `block_streaming_content`. `set_profile_blocked_applications()` isn't verified against a live network.

Content filtering is an Eero Plus feature. Without a subscription, a write can raise `EeroPremiumRequiredException`, or it can return HTTP 200 and change nothing. Filtering applies only when the network's DNS-policy subsystem is on, which the network resource reports in `data.premium_dns.dns_policies_enabled`. Read the current settings first, send only the flags that differ, and read the settings back afterward. For details on each method, see the [`dns-policies` reference](/reference/client/dns-policies/).

## Related

- [Devices](/guides/devices/): find device URLs and pause a single device.
- [Network targeting and caching](/guides/targeting-and-caching/): set a preferred network for the schedule methods.
- [Recipes](/guides/recipes/): complete scripts for common automation tasks.
