---
title: "account — AccountAPI"
description: "AccountAPI (api.account) methods that read the signed-in account and change its name, email, phone, and marketing consents, with signatures, parameters, return values, and side effects."
sidebar:
  label: "account"
  order: 2
---

Access `AccountAPI` as `api.account` on an [`EeroAPI`](/reference/eero-api/) instance; every network-scoped method requires the network ID. For network resolution and caching, use the [`EeroClient` methods](/reference/client/account/).

## Methods

| Method | Description |
|---|---|
| [`get_account`](#get_account) | Get the caller's account record. |
| [`get_sms_countries`](#get_sms_countries) | Get the SMS country-code catalog. |
| [`set_consents`](#set_consents) | Set the account's marketing-email consent. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_email`](#set_email) | Set the account's email address. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_name`](#set_name) | Set the account's display name. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`set_phone`](#set_phone) | Set the account's phone number. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`verify_email`](#verify_email) | Confirm a pending email change with its verification code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |
| [`verify_phone`](#verify_phone) | Confirm a pending phone number change with its verification code. <span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span> |

## Reference

### get_account

Get the caller's account record.

```python
async def get_account() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs `account`. Because this class is an `AuthenticatedAPI`, a `401 error.session.refresh` response refreshes the session and replays the request once.

Called by [`EeroClient.get_account`](/reference/client/account/#get_account).

### get_sms_countries

Get the SMS country-code catalog.

```python
async def get_sms_countries() -> Dict[str, Any]: ...
```

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

GETs `countries/sms`.

Called by [`EeroClient.get_sms_countries`](/reference/client/account/#get_sms_countries).

### set_consents

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's marketing-email consent.

```python
async def set_consents(*, marketing_emails: bool) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `marketing_emails` | `bool` | Required | Whether marketing emails are consented to. Keyword-only. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`marketing_emails=<"true"|"false">`) to `account/consents`.

Called by [`EeroClient.set_account_consents`](/reference/client/account/#set_account_consents).

### set_email

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's email address.

```python
async def set_email(email: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `email` | `str` | Required | The new email address. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`email=<value>`) to `account/email`. The new address is not active until confirmed via `verify_email`. The email value is never logged.

Called by [`EeroClient.set_account_email`](/reference/client/account/#set_account_email).

### set_name

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's display name.

```python
async def set_name(name: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `name` | `str` | Required | The new display name. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`name=<value>`) to `account/name`.

Called by [`EeroClient.set_account_name`](/reference/client/account/#set_account_name).

### set_phone

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Set the account's phone number.

```python
async def set_phone(phone: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `phone` | `str` | Required | The new phone number. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded PUT (`phone=<value>`) to `account/phone`. The new number is not active until confirmed via `verify_phone`. The phone value is never logged.

Called by [`EeroClient.set_account_phone`](/reference/client/account/#set_account_phone).

### verify_email

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Confirm a pending email change with its verification code.

```python
async def verify_email(code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `code` | `str` | Required | The verification code sent to the new email address. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded POST (`code=<value>`) to `account/email/verify`. The code value is never logged.

Called by [`EeroClient.verify_account_email`](/reference/client/account/#verify_account_email).

### verify_phone

<span class="api-tag api-tag--write" title="Changes state on the network or account">write</span> <span class="api-tag api-tag--unverified" title="Logs a WARNING: side effects not fully characterized">unverified write</span>

Confirm a pending phone number change with its verification code.

```python
async def verify_phone(code: str) -> Dict[str, Any]: ...
```

**Parameters**

| Name | Type | Default | Description |
|---|---|---|---|
| `code` | `str` | Required | The verification code sent to the new phone number. |

**Returns:** `Dict[str, Any]`: Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

Issues a form-encoded POST (`code=<value>`) to `account/phone/verify`. The code value is never logged.

Called by [`EeroClient.verify_account_phone`](/reference/client/account/#verify_account_phone).
