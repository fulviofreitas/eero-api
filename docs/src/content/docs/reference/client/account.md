---
title: "Account"
description: "EeroClient methods that read the signed-in account and change its name, email, phone, and marketing consents, with signatures, parameters, return values, and side effects."
sidebar:
  order: 2
---

These are `EeroClient` methods that wrap [`api.account`](/reference/domains/account/). Methods that take `network_id` resolve it as described in [Network targeting and caching](/guides/targeting-and-caching/).

## Methods

| Method | Description |
|---|---|
| [`get_account`](#get_account) | Get account information. <span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span> |
| [`get_sms_countries`](#get_sms_countries) | Get the SMS country list. |
| [`set_account_consents`](#set_account_consents) | Set account consents. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_account_email`](#set_account_email) | Start an account e-mail change. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_account_name`](#set_account_name) | Set the account name. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_account_phone`](#set_account_phone) | Start an account phone change. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`verify_account_email`](#verify_account_email) | Verify an account e-mail change. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`verify_account_phone`](#verify_account_phone) | Verify an account phone change. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_account

<span class="api-tag api-tag--cached" title="Served from the in-memory cache; pass refresh_cache=True to bypass">cached</span>

Get account information.

```python
async def get_account(refresh_cache: bool = False) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `refresh_cache` | `bool` | `False` | Whether to refresh the cache. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

Wraps [`api.account.get_account`](/reference/domains/account/#get_account).

### get_sms_countries

Get the SMS country list.

```python
async def get_sms_countries() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.get_sms_countries`](/reference/domains/account/#get_sms_countries).

### set_account_consents

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set account consents.

```python
async def set_account_consents(*, marketing_emails: bool) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `marketing_emails` | `bool` | Required | Whether marketing emails are consented to. Keyword-only. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.set_consents`](/reference/domains/account/#set_consents).

### set_account_email

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Start an account e-mail change.

```python
async def set_account_email(email: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `email` | `str` | Required | The new email address. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.set_email`](/reference/domains/account/#set_email).

### set_account_name

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account name.

```python
async def set_account_name(name: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | Required | The new display name. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.set_name`](/reference/domains/account/#set_name).

### set_account_phone

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Start an account phone change.

```python
async def set_account_phone(phone: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `phone` | `str` | Required | The new phone number. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.set_phone`](/reference/domains/account/#set_phone).

### verify_account_email

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Verify an account e-mail change.

```python
async def verify_account_email(code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `code` | `str` | Required | The verification code sent to the new email address. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.verify_email`](/reference/domains/account/#verify_email).

### verify_account_phone

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Verify an account phone change.

```python
async def verify_account_phone(code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `code` | `str` | Required | The verification code sent to the new phone number. |

**Returns:** `Dict[str, Any]`: the raw API response.

Wraps [`api.account.verify_phone`](/reference/domains/account/#verify_phone).
