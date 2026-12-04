---
title: "Account"
description: "EeroClient methods for Account (api.account): signatures, parameters, return values and side effects."
sidebar:
  order: 2
---

These are `EeroClient` methods. Every method returns the raw JSON envelope from the Eero Cloud API, unmodified. Each entry links to the method it wraps; the domain class is documented on [`api.account`](/reference/domains/account/).

## Methods

| Method | Summary | `refresh_cache` |
|---|---|---|
| [`get_account`](#get_account) | Get account information | yes |
| [`get_sms_countries`](#get_sms_countries) | Get the SMS country list |  |
| [`set_account_consents`](#set_account_consents) | Set account consents (unverified write) |  |
| [`set_account_email`](#set_account_email) | Start an account e-mail change (unverified write) |  |
| [`set_account_name`](#set_account_name) | Set the account name (unverified write) |  |
| [`set_account_phone`](#set_account_phone) | Start an account phone change (unverified write) |  |
| [`verify_account_email`](#verify_account_email) | Verify an account e-mail change (unverified write) |  |
| [`verify_account_phone`](#verify_account_phone) | Verify an account phone change (unverified write) |  |

## Reference

### get_account

```python
async def get_account(refresh_cache: bool = False) -> Dict[str, Any]: ...
```

:::note[Network and cache]
- Served from the in-memory cache when fresh; pass `refresh_cache=True` to bypass it.
:::

Get account information - returns raw Eero API response.

**Parameters**

- `refresh_cache`: Whether to refresh the cache

**Returns:** Raw API response: `{"meta": {...}, "data": {...}}`

**Wraps:** [`api.account.get_account`](/reference/domains/account/#get_account)

### get_sms_countries

```python
async def get_sms_countries() -> Dict[str, Any]: ...
```

Get the SMS country list - returns raw Eero API response.

**Wraps:** [`api.account.get_sms_countries`](/reference/domains/account/#get_sms_countries)

### set_account_consents

```python
async def set_account_consents(*, marketing_emails: bool) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.set_consents` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Set account consents - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.set_consents`](/reference/domains/account/#set_consents)

### set_account_email

```python
async def set_account_email(email: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.set_email` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Start an account e-mail change - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.set_email`](/reference/domains/account/#set_email)

### set_account_name

```python
async def set_account_name(name: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.set_name` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Set the account name - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.set_name`](/reference/domains/account/#set_name)

### set_account_phone

```python
async def set_account_phone(phone: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.set_phone` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

Start an account phone change - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.set_phone`](/reference/domains/account/#set_phone)

### verify_account_email

```python
async def verify_account_email(code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.verify_email` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Verify an account e-mail change - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.verify_email`](/reference/domains/account/#verify_email)

### verify_account_phone

```python
async def verify_account_phone(code: str) -> Dict[str, Any]: ...
```

:::note[Logs a WARNING]
The wrapped `api.account.verify_phone` call logs one `WARNING` before sending the request ("Issuing write (…): its side effects have not been fully characterised against a live network …"). Read the current state first, skip the write when it already matches, and never retry a failed write in a loop.
:::

:::note[Network and cache]
- Invalidates the related cached sections after the call.
:::

Verify an account phone change - returns raw Eero API response (unverified write).

**Wraps:** [`api.account.verify_phone`](/reference/domains/account/#verify_phone)
