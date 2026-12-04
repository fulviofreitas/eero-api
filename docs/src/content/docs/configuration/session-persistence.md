---
title: Session persistence
description: Where eero-api stores the session token. The OS keyring, a 0600 JSON file, both chained together, or memory only; how the backend is chosen; and recipes for desktops, servers, containers and CI.
---

After a successful `verify()` or `set_session_token()`, the SDK saves the session token so the next run can skip the login. Two constructor arguments decide where it goes: `use_keyring` and `cookie_file`. Both [`EeroClient`](/reference/eero-client/#constructor) and [`EeroAPI`](/reference/eero-api/#constructor) accept them.

## Choosing a backend

| `use_keyring` | `cookie_file` | Where the token is stored |
|---|---|---|
| `True` (default) | not set (default) | The OS keyring only |
| `True` | a path | The OS keyring, with the file as a fallback |
| `False` | a path | The file only |
| `False` | not set | Memory only. Lost when the process exits |

```python
from eero import EeroClient

EeroClient()                                                  # keyring
EeroClient(cookie_file="~/.config/eero/session.json")         # keyring, file fallback
EeroClient(use_keyring=False, cookie_file="/data/eero.json")  # file
EeroClient(use_keyring=False)                                 # memory only
```

The stored record is small: the token plus a schema version, `{"session_id": "...", "schema_version": 2}`. Records written by older releases are migrated to this shape the first time they are loaded.

Storage is read once, when you enter `async with`. It is written by `verify()` and `set_session_token()`, and deleted from every backend by `logout()`, `clear_session_token()` and `clear_auth_data()`. `login()` never writes it.

Storage work runs on a worker thread, so a slow keyring or disk does not block your event loop.

## The OS keyring

The default backend uses the [`keyring`](https://pypi.org/project/keyring/) package, which picks a platform store:

| Platform | Store |
|---|---|
| macOS | Keychain |
| Windows | Windows Credential Locker |
| Linux desktop | Secret Service (GNOME Keyring, KWallet) |

The entry is stored under service name `eero-api` and account name `auth-tokens`. You can inspect or delete it with your platform's keyring tool.

Keyring failures are never fatal. A locked keyring or a missing Secret Service raises nothing: loading returns no session, and saving reports failure. Every save is read back, so a keyring backend that accepts writes but keeps nothing is caught too.

:::caution[A keyring that keeps nothing]
With the keyring as the only backend, a save that was not retained leaves the session working **for this process only**. The SDK logs a `WARNING` (it never logs the token) and `client.credentials_persisted` becomes `False`. The next run asks for a new code. Add a `cookie_file`, or switch to file storage, on such machines.
:::

```python title="check_persistence.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        if not client.is_authenticated:
            await client.login("you@example.com")
            await client.verify(input("Verification code: ").strip())
            if not client.credentials_persisted:
                print("Warning: the session will be lost when this script exits.")


asyncio.run(main())
```

## The credential file

When you pass `cookie_file`, the SDK writes a small JSON file:

- `~` is expanded and the path is made absolute. There is no default path. You always name the file yourself.
- The parent directory is created if it does not exist.
- The file is written to a temporary file with mode `0600` (owner read and write only), synced and then atomically renamed into place. A crash leaves the old file or the new one, never a half-written file.
- The SDK refuses to write through a symlink at that path.
- Every write is read back to confirm it.

The file holds the token in plain text. Its protection is the file mode and whatever protects the disk or volume it lives on. Treat it like a private key.

## The keyring with a file fallback

With `use_keyring=True` and a `cookie_file`, the two backends are chained:

- **Saving** writes the keyring first and reads it back. Only if that fails, or the keyring did not keep the token, is the file written.
- **Loading** tries the keyring first. If only the file holds a session, it is copied into the keyring and the file copy is removed once the copy is confirmed.
- **Clearing** clears both. It raises only if both backends fail.

This makes the combination safe to use everywhere. On a desktop the token lives in the keyring. On a server with a non-working keyring it lives in the file.

## Memory only

`use_keyring=False` without a `cookie_file` keeps the token in memory for the life of the process. Nothing is written to disk, and nothing warns you that the session will not survive.

Use it on purpose: in tests, in serverless functions, or in jobs that call `set_session_token()` with a fresh secret on every run.

## Recipes

| Where the code runs | Construct the client with | Notes |
|---|---|---|
| Desktop or laptop | `EeroClient()` | The OS keyring encrypts the token at rest |
| Headless Linux server | `EeroClient(use_keyring=False, cookie_file="/var/lib/myapp/eero.json")` | Most servers have no Secret Service |
| Container | `EeroClient(use_keyring=False, cookie_file="/data/eero.json")` | Mount `/data` as a volume so the session survives restarts |
| CI pipeline | `EeroClient(use_keyring=False)` plus `set_session_token()` | Seed the token from your CI secret store on every run |
| Serverless | `EeroClient(use_keyring=False)` plus `set_session_token()` | Nothing to persist between invocations |
| Unsure | `EeroClient(cookie_file="~/.config/eero/session.json")` | Uses the keyring where it works and the file where it does not |

See [Authentication](/configuration/authentication/#non-interactive-use-and-ci) for the `set_session_token()` pattern.

## Custom storage

You cannot plug your own storage class into `EeroClient` or `EeroAPI`. The backend is always chosen from `use_keyring` and `cookie_file`. The backend classes in `eero.api.auth_storage` can be imported, but the clients do not accept them.

If you keep the token somewhere else, such as a cloud secrets manager, move it in and out yourself:

- Read the secret and call `set_session_token(token)` after entering the client.
- Call `clear_session_token()` or `logout()` when you are done.
- Or sync the secret into a file before the process starts and point `cookie_file` at it.

## Rotating and clearing

| Goal | Call |
|---|---|
| Switch to a new token you obtained elsewhere | `await client.set_session_token(new_token)` |
| Forget the session locally, without contacting Eero | `await client.clear_session_token()` |
| End the session on the server too | `await client.logout()` |
| Forget the session and reset the preferred network | `await client.clear_auth_data()` |

Each of these also clears the client's cache, so data from the old session is never served to the new one.
