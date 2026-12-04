---
title: "account — AccountAPI"
description: "Account API for Eero: the 8 public members of AccountAPI (api.account)."
sidebar:
  label: "account"
  order: 2
---

`AccountAPI` is reached as `api.account` on an [`EeroAPI`](/reference/eero-api/) instance. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. The transport methods every domain class inherits (`get`, `post`, `put`, `delete`, `session`, `user_agent`, `close`) are documented once on [`EeroAPI`](/reference/eero-api/).

| | |
|---|---|
| Class | `AccountAPI` |
| Module | `eero.api.account` |
| Access | `api.account` |

## Class docstring

Account API for Eero.

Reads and manages the caller's own account profile: the account record,
display name, email, phone, marketing consent, and the SMS country-code
catalogue. All methods
return raw, unmodified JSON responses from the Eero Cloud API.
Response format: {"meta": {...}, "data": {...}}

## Members

| Member | Kind | Summary |
|---|---|---|
| [`get_account`](#get_account) | async | Get the caller's account record |
| [`get_sms_countries`](#get_sms_countries) | async | Get the SMS country-code catalogue |
| [`set_consents`](#set_consents) | async | Set the account's marketing-email consent |
| [`set_email`](#set_email) | async | Set the account's email address |
| [`set_name`](#set_name) | async | Set the account's display name |
| [`set_phone`](#set_phone) | async | Set the account's phone number |
| [`verify_email`](#verify_email) | async | Confirm a pending email change with its verification code |
| [`verify_phone`](#verify_phone) | async | Confirm a pending phone number change with its verification code |

## Reference

### get_account

```python
async def get_account() -> Dict[str, Any]: ...
```

Get the caller's account record.

GETs `account`. Because this class is an `AuthenticatedAPI`, a
`401 error.session.refresh` response refreshes the session and
replays the request once.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_account`](/reference/client/account/#get_account)

### get_sms_countries

```python
async def get_sms_countries() -> Dict[str, Any]: ...
```

Get the SMS country-code catalogue.

GETs `countries/sms`.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.get_sms_countries`](/reference/client/account/#get_sms_countries)

### set_consents

```python
async def set_consents(*, marketing_emails: bool) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's marketing-email consent.

Issues a form-encoded PUT (`marketing_emails=<"true"|"false">`) to
`account/consents`.

**Parameters**

- `marketing_emails`: Whether marketing emails are consented to.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_account_consents`](/reference/client/account/#set_account_consents)

### set_email

```python
async def set_email(email: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's email address.

Issues a form-encoded PUT (`email=<value>`) to `account/email`.
The new address is not active until confirmed via `verify_email`.
The email value is never logged.

**Parameters**

- `email`: The new email address.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_account_email`](/reference/client/account/#set_account_email)

### set_name

```python
async def set_name(name: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's display name.

Issues a form-encoded PUT (`name=<value>`) to `account/name`.

**Parameters**

- `name`: The new display name.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_account_name`](/reference/client/account/#set_account_name)

### set_phone

```python
async def set_phone(phone: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Set the account's phone number.

Issues a form-encoded PUT (`phone=<value>`) to `account/phone`.
The new number is not active until confirmed via `verify_phone`.
The phone value is never logged.

**Parameters**

- `phone`: The new phone number.

**Returns:** Raw API response: `{"meta": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.set_account_phone`](/reference/client/account/#set_account_phone)

### verify_email

```python
async def verify_email(code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Confirm a pending email change with its verification code.

Issues a form-encoded POST (`code=<value>`) to
`account/email/verify`. The code value is never logged.

**Parameters**

- `code`: The verification code sent to the new email address.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.verify_account_email`](/reference/client/account/#verify_account_email)

### verify_phone

```python
async def verify_phone(code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
Logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Confirm a pending phone number change with its verification code.

Issues a form-encoded POST (`code=<value>`) to
`account/phone/verify`. The code value is never logged.

**Parameters**

- `code`: The verification code sent to the new phone number.

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Raises**

- `EeroAuthenticationException`: If not authenticated
- `EeroAPIException`: If the API returns an error

**Client wrapper:** [`EeroClient.verify_account_phone`](/reference/client/account/#verify_account_phone)
