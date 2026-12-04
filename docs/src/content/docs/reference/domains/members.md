---
title: "members — MembersAPI"
description: "MembersAPI (api.members) methods that list members and invites, create and manage invites, and promote or remove admins, with signatures, parameters, return values, and side effects."
sidebar:
  label: "members"
  order: 19
---

Access `MembersAPI` as `api.members` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/members/).

## Methods

| Method | Description |
|---|---|
| [`cancel_pending_admin`](#cancel_pending_admin) | Cancel all pending admin-promotion invites for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`create_invite`](#create_invite) | Create an invite for the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_invite`](#delete_invite) | Cancel a pending invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_invites`](#get_invites) | Get the network's pending invites. |
| [`get_members`](#get_members) | Get the network's members. |
| [`promote_member`](#promote_member) | Promote a member to admin. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`query_invite`](#query_invite) | Look up an external invite by its code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`remove_admin`](#remove_admin) | Remove an admin from the network. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`respond_to_invite`](#respond_to_invite) | Accept or decline an external or promotion invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_invite`](#update_invite) | Rename a pending invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### cancel_pending_admin

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Cancel all pending admin-promotion invites for the network.

```python
async def cancel_pending_admin(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs the two-character body `""` to `networks/{id}/invites/cancel_pending_admin`, the shape the API accepts for this parameterless operation.

Called by [`EeroClient.cancel_pending_admin`](/reference/client/members/#cancel_pending_admin).

### create_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create an invite for the network.

```python
async def create_invite(
    network_id: str,
    *,
    role: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `role` | `str` | Required | The invited role, `"owner"` or `"admin"` (case-insensitive). Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"invite_id": ..., "invite_role": ..., "invite_url": ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If `role` is not `"owner"` or `"admin"`
- `EeroAPIException`: If the API returns an error

POSTs a JSON body (`{"invite_role": ...}`) to `networks/{id}/invites`.

Called by [`EeroClient.create_invite`](/reference/client/members/#create_invite).

### delete_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Cancel a pending invite.

```python
async def delete_invite(
    network_id: str,
    invite_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the invite belongs to. |
| `invite_id` | `str` | Required | The invite's bare ID, path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

DELETEs `networks/{id}/invites/{invite}`.

Called by [`EeroClient.delete_invite`](/reference/client/members/#delete_invite).

### get_invites

Get the network's pending invites.

```python
async def get_invites(network_id: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Unverified.

GETs `networks/{id}/invites`.

Called by [`EeroClient.get_invites`](/reference/client/members/#get_invites).

### get_members

Get the network's members.

```python
async def get_members(
    network_id: str,
    *,
    parent: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `parent` | `Optional[Mapping[str, Any]]` | `None` | The network's own cached envelope, if the caller has one; when supplied, its published `members` link is used instead of the default template. Read only; never mutated. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"members": [...]}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Live-verified.

GETs the network's `members` link.

Called by [`EeroClient.get_members`](/reference/client/members/#get_members).

### promote_member

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Promote a member to admin.

```python
async def promote_member(
    network_id: str,
    member_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `member_id` | `str` | Required | The member's ID. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {"invite_id": ..., "member_user_name": ...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs a JSON body (`{"member_id": ...}`) to `networks/{id}/member_promotion`.

Called by [`EeroClient.promote_member`](/reference/client/members/#promote_member).

### query_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Look up an external invite by its code.

```python
async def query_invite(invite_code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `invite_code` | `str` | Required | The invite code to look up. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

POSTs a JSON body (`{"invite_code": ...}`) to `/2.2/inviteQuery`. Not network-scoped: this endpoint resolves an invite code to the network and role it grants access to. The invite code is never logged.

Called by [`EeroClient.query_invite`](/reference/client/members/#query_invite).

### remove_admin

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Remove an admin from the network.

```python
async def remove_admin(
    network_id: str,
    user_id: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the admin belongs to. |
| `user_id` | `str` | Required | The admin user's ID. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

DELETEs `networks/{id}/admins/{user}`.

Called by [`EeroClient.remove_admin`](/reference/client/members/#remove_admin).

### respond_to_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Accept or decline an external or promotion invite.

```python
async def respond_to_invite(
    network_id: str,
    *,
    accept: bool,
    invite_id: Optional[str] = None,
    invite_code: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | A bare network ID, API-returned path, or absolute URL. |
| `accept` | `bool` | Required | `True` to accept the invite, `False` to decline it. Keyword-only. |
| `invite_id` | `Optional[str]` | `None` | The promotion invite's ID. Mutually exclusive with `invite_code`. Keyword-only. |
| `invite_code` | `Optional[str]` | `None` | The external invite's code. Mutually exclusive with `invite_id`. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroValidationException`: If neither or both of `invite_id`/ `invite_code` are supplied
- `EeroAPIException`: If the API returns an error

POSTs a JSON body to `networks/{id}/invites/response`. Exactly one of `invite_id` (a promotion invite, already scoped to this network) or `invite_code` (an external invite, identified by its shared code) must be supplied.

Called by [`EeroClient.respond_to_invite`](/reference/client/members/#respond_to_invite).

### update_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Rename a pending invite.

```python
async def update_invite(
    network_id: str,
    invite_id: str,
    *,
    invite_nickname: str,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `str` | Required | ID of the network the invite belongs to. |
| `invite_id` | `str` | Required | The invite's bare ID, path, or absolute URL. |
| `invite_nickname` | `str` | Required | The new nickname for the invite. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

PUTs a JSON body (`{"invite_nickname": ...}`) to `networks/{id}/invites/{invite}`.

Called by [`EeroClient.update_invite`](/reference/client/members/#update_invite).
