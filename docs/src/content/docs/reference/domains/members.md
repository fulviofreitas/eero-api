---
title: "members — MembersAPI"
description: "Members API for Eero: the 10 public members of MembersAPI (api.members)."
sidebar:
  label: "members"
  order: 19
---

`MembersAPI` is reached as `api.members` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Where a method takes `network_id` it is required: this layer has no preferred network and no auto-discovery (use [`EeroClient`](/reference/eero-client/) for that). The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `MembersAPI` |
| Module | `eero.api.members` |
| Access | `api.members` |

## Class docstring

Members API for Eero.

Manages network members, invites, and admin promotion/removal. All
methods return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`cancel_pending_admin`](#cancel_pending_admin) | async | Cancel all pending admin-promotion invites for the network |
| [`create_invite`](#create_invite) | async | Create an invite for the network |
| [`delete_invite`](#delete_invite) | async | Cancel a pending invite |
| [`get_invites`](#get_invites) | async | Get the network's pending invites. Unverified |
| [`get_members`](#get_members) | async | Get the network's members. Live-verified |
| [`promote_member`](#promote_member) | async | Promote a member to admin |
| [`query_invite`](#query_invite) | async | Look up an external invite by its code |
| [`remove_admin`](#remove_admin) | async | Remove an admin from the network |
| [`respond_to_invite`](#respond_to_invite) | async | Accept or decline an external or promotion invite |
| [`update_invite`](#update_invite) | async | Rename a pending invite |

## Reference

### cancel_pending_admin

```python
async def cancel_pending_admin(network_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Cancel all pending admin-promotion invites for the network.

POSTs the two-character body `""` to
`networks/{id}/invites/cancel_pending_admin`, the shape the API
accepts for this parameterless operation.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.cancel_pending_admin`](/reference/client/members/#cancel_pending_admin)

### create_invite

```python
async def create_invite(network_id: str, *, role: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Create an invite for the network.

POSTs a JSON body (`{"invite_role": ...}`) to
`networks/{id}/invites`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `role`: The invited role, `"owner"` or `"admin"` (case-insensitive).

**Returns:** Raw API response: `{"meta": {...}, "data": {"invite_id": ..., "invite_role": ..., "invite_url": ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `role` is not `"owner"` or `"admin"`
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.create_invite`](/reference/client/members/#create_invite)

### delete_invite

```python
async def delete_invite(network_id: str, invite_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Cancel a pending invite.

DELETEs `networks/{id}/invites/{invite}`.

**Parameters**

- `network_id`: ID of the network the invite belongs to.
- `invite_id`: The invite's bare ID, path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.delete_invite`](/reference/client/members/#delete_invite)

### get_invites

```python
async def get_invites(network_id: str) -> Dict[str, Any]: ...
```

Get the network's pending invites. Unverified.

GETs `networks/{id}/invites`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_invites`](/reference/client/members/#get_invites)

### get_members

```python
async def get_members(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

Get the network's members. Live-verified.

GETs the network's `members` link.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `parent`: The network's own cached envelope, if the caller has one; when supplied, its published `members` link is used instead of the default template. Read only; never mutated.

**Returns:** Raw API response: `{"meta": {...}, "data": {"members": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_members`](/reference/client/members/#get_members)

### promote_member

```python
async def promote_member(network_id: str, member_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Promote a member to admin.

POSTs a JSON body (`{"member_id": ...}`) to
`networks/{id}/member_promotion`.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `member_id`: The member's ID.

**Returns:** Raw API response: `{"meta": {...}, "data": {"invite_id": ..., "member_user_name": ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.promote_member`](/reference/client/members/#promote_member)

### query_invite

```python
async def query_invite(invite_code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Look up an external invite by its code.

POSTs a JSON body (`{"invite_code": ...}`) to `/2.2/inviteQuery`.
Not network-scoped: this endpoint resolves an invite code to the
network and role it grants access to. The invite code is never
logged.

**Parameters**

- `invite_code`: The invite code to look up.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.query_invite`](/reference/client/members/#query_invite)

### remove_admin

```python
async def remove_admin(network_id: str, user_id: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Remove an admin from the network.

DELETEs `networks/{id}/admins/{user}`.

**Parameters**

- `network_id`: ID of the network the admin belongs to.
- `user_id`: The admin user's ID.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.remove_admin`](/reference/client/members/#remove_admin)

### respond_to_invite

```python
async def respond_to_invite(
    network_id: str,
    *,
    accept: bool,
    invite_id: Optional[str] = None,
    invite_code: Optional[str] = None,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Accept or decline an external or promotion invite.

POSTs a JSON body to `networks/{id}/invites/response`. Exactly one
of `invite_id` (a promotion invite, already scoped to this
network) or `invite_code` (an external invite, identified by its
shared code) must be supplied.

**Parameters**

- `network_id`: A bare network ID, API-returned path, or absolute URL.
- `accept`: `True` to accept the invite, `False` to decline it.
- `invite_id`: The promotion invite's ID. Mutually exclusive with `invite_code`.
- `invite_code`: The external invite's code. Mutually exclusive with `invite_id`.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither or both of `invite_id`/ `invite_code` are supplied
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.respond_to_invite`](/reference/client/members/#respond_to_invite)

### update_invite

```python
async def update_invite(
    network_id: str,
    invite_id: str,
    *,
    invite_nickname: str,
) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Rename a pending invite.

PUTs a JSON body (`{"invite_nickname": ...}`) to
`networks/{id}/invites/{invite}`.

**Parameters**

- `network_id`: ID of the network the invite belongs to.
- `invite_id`: The invite's bare ID, path, or absolute URL.
- `invite_nickname`: The new nickname for the invite.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.update_invite`](/reference/client/members/#update_invite)
