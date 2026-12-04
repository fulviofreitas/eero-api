---
title: "Members and invites"
description: "EeroClient methods that list members and invites, create and manage invites, and promote or remove admins, with signatures, parameters, return values, and side effects."
sidebar:
  order: 19
---

These are `EeroClient` methods that wrap [`api.members`](/reference/domains/members/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`cancel_pending_admin`](#cancel_pending_admin) | Cancel a pending admin invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`create_invite`](#create_invite) | Create an invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`delete_invite`](#delete_invite) | Delete an invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`get_invites`](#get_invites) | Get pending invites (unverified: 403 on some accounts). |
| [`get_members`](#get_members) | Get the network's members (verified read). |
| [`promote_member`](#promote_member) | Promote a member to admin. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`query_invite`](#query_invite) | Look up an invite by code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`remove_admin`](#remove_admin) | Remove an admin. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`respond_to_invite`](#respond_to_invite) | Respond to an invite. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`update_invite`](#update_invite) | Update an invite's nickname. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### cancel_pending_admin

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Cancel a pending admin invite.

```python
async def cancel_pending_admin(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.cancel_pending_admin`](/reference/domains/members/#cancel_pending_admin).

### create_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Create an invite.

```python
async def create_invite(
    *,
    role: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `role` | `str` | Required | The invited role, `"owner"` or `"admin"` (case-insensitive). Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.create_invite`](/reference/domains/members/#create_invite).

### delete_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Delete an invite.

```python
async def delete_invite(
    invite_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `invite_id` | `str` | Required | The invite's bare ID, path, or absolute URL. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.delete_invite`](/reference/domains/members/#delete_invite).

### get_invites

Get pending invites (unverified: 403 on some accounts).

```python
async def get_invites(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.get_invites`](/reference/domains/members/#get_invites).

### get_members

Get the network's members (verified read).

```python
async def get_members(network_id: Optional[str] = None) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.get_members`](/reference/domains/members/#get_members).

### promote_member

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Promote a member to admin.

```python
async def promote_member(
    member_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `member_id` | `str` | Required | The member's ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.promote_member`](/reference/domains/members/#promote_member).

### query_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Look up an invite by code.

```python
async def query_invite(invite_code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `invite_code` | `str` | Required | The invite code to look up. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.query_invite`](/reference/domains/members/#query_invite).

### remove_admin

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Remove an admin.

```python
async def remove_admin(
    user_id: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `user_id` | `str` | Required | The admin user's ID. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.remove_admin`](/reference/domains/members/#remove_admin).

### respond_to_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Respond to an invite.

```python
async def respond_to_invite(
    *,
    accept: bool,
    invite_id: Optional[str] = None,
    invite_code: Optional[str] = None,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `accept` | `bool` | Required | `True` to accept the invite, `False` to decline it. Keyword-only. |
| `invite_id` | `Optional[str]` | `None` | The promotion invite's ID. Mutually exclusive with `invite_code`. Keyword-only. |
| `invite_code` | `Optional[str]` | `None` | The external invite's code. Mutually exclusive with `invite_id`. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.respond_to_invite`](/reference/domains/members/#respond_to_invite).

### update_invite

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Update an invite's nickname.

```python
async def update_invite(
    invite_id: str,
    *,
    invite_nickname: str,
    network_id: Optional[str] = None,
) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `invite_id` | `str` | Required | The invite's bare ID, path, or absolute URL. |
| `invite_nickname` | `str` | Required | The new nickname for the invite. Keyword-only. |
| `network_id` | `Optional[str]` | `None` | ID of the network. `None` uses the preferred network. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.members.update_invite`](/reference/domains/members/#update_invite).
