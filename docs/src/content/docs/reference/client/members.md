---
title: "Members and invites"
description: "EeroClient methods for Members and invites (api.members): signatures, parameters, return values and side effects."
sidebar:
  order: 19
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Methods that take `network_id` resolve it per the rules on [Network targeting and caching](/guides/targeting-and-caching/): an explicit argument wins, then the preferred network; only the methods marked *auto-discover* fall back to the first network of the account. Each entry links to the method it wraps; the domain class is documented on [`api.members`](/reference/domains/members/).

## Methods

| Method | Summary | `network_id` |
|---|---|---|
| [`cancel_pending_admin`](#cancel_pending_admin) | Cancel a pending admin invite (unverified write) | explicit or preferred |
| [`create_invite`](#create_invite) | Create an invite (unverified write) | explicit or preferred |
| [`delete_invite`](#delete_invite) | Delete an invite (unverified write) | explicit or preferred |
| [`get_invites`](#get_invites) | Get pending invites (unverified: 403 on some accounts) | explicit or preferred |
| [`get_members`](#get_members) | Get the network's members (verified read) | explicit or preferred |
| [`promote_member`](#promote_member) | Promote a member to admin (unverified write) | explicit or preferred |
| [`query_invite`](#query_invite) | Look up an invite by code (unverified) | — |
| [`remove_admin`](#remove_admin) | Remove an admin (unverified write) | explicit or preferred |
| [`respond_to_invite`](#respond_to_invite) | Respond to an invite (unverified write) | explicit or preferred |
| [`update_invite`](#update_invite) | Update an invite's nickname (unverified write) | explicit or preferred |

## Reference

### cancel_pending_admin

```python
async def cancel_pending_admin(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.cancel_pending_admin` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Cancel a pending admin invite - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.cancel_pending_admin`](/reference/domains/members/#cancel_pending_admin)

### create_invite

```python
async def create_invite(
    *,
    role: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.create_invite` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Create an invite - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.create_invite`](/reference/domains/members/#create_invite)

### delete_invite

```python
async def delete_invite(
    invite_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.delete_invite` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Delete an invite - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.delete_invite`](/reference/domains/members/#delete_invite)

### get_invites

```python
async def get_invites(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get pending invites - returns raw Eero API response (unverified: 403 on some accounts).

**Wraps:** [`api.members.get_invites`](/reference/domains/members/#get_invites)

### get_members

```python
async def get_members(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Get the network's members - returns raw Eero API response (verified read).

**Wraps:** [`api.members.get_members`](/reference/domains/members/#get_members)

### promote_member

```python
async def promote_member(
    member_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.promote_member` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Promote a member to admin - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.promote_member`](/reference/domains/members/#promote_member)

### query_invite

```python
async def query_invite(invite_code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.query_invite` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Look up an invite by code - returns raw Eero API response (unverified).

**Wraps:** [`api.members.query_invite`](/reference/domains/members/#query_invite)

### remove_admin

```python
async def remove_admin(
    user_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.remove_admin` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Remove an admin - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.remove_admin`](/reference/domains/members/#remove_admin)

### respond_to_invite

```python
async def respond_to_invite(
    *,
    accept: bool,
    invite_id: Optional[str] = None,
    invite_code: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.respond_to_invite` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Respond to an invite - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.respond_to_invite`](/reference/domains/members/#respond_to_invite)

### update_invite

```python
async def update_invite(
    invite_id: str,
    *,
    invite_nickname: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.members.update_invite` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- `network_id`: the explicit argument, else the preferred network. **No auto-discovery**: raises `EeroException` when neither is set.
:::

Update an invite's nickname - returns raw Eero API response (unverified write).

**Wraps:** [`api.members.update_invite`](/reference/domains/members/#update_invite)
