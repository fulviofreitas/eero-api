---
title: Session persistence
description: Choose where eero-api stores the session token (the OS keyring, a 0600 JSON file, both chained, or memory only) with the use_keyring and cookie_file options, and pick the right setting for desktops, servers, containers, and CI.
---

Choose where the SDK stores your session token so that later runs skip the login. Two constructor arguments control storage: `use_keyring` and `cookie_file`. Both [`EeroClient`](/reference/eero-client/#constructor) and [`EeroAPI`](/reference/eero-api/#constructor) accept them.

## Choose a storage backend

| `use_keyring` | `cookie_file` | Where the SDK stores the session token |
|---|---|---|
| `True` (default) | Not set (default) | The OS keyring only |
| `True` | A path | The OS keyring, with the file as a fallback |
| `False` | A path | The file only |
| `False` | Not set | Memory only. The token is lost when the process exits |

```python title="storage_options.py"
from eero import EeroClient

keyring_only = EeroClient()
keyring_with_file = EeroClient(cookie_file="~/.config/eero/session.json")
file_only = EeroClient(use_keyring=False, cookie_file="/data/eero.json")
memory_only = EeroClient(use_keyring=False)
```

Constructing a client doesn't touch storage. Storage is used at these points:

- **Read:** once, when you enter `async with`.
- **Write:** by `verify()` and `set_session_token()`. `login()` never writes to storage.
- **Delete from every backend:** by `logout()`, `clear_session_token()`, and `clear_auth_data()`.

The stored record contains the session token and a schema version: `{"session_id": "...", "schema_version": 2}`. The SDK migrates records that older releases wrote to this shape the first time it loads them.

Storage work runs on a worker thread, so a slow keyring or disk doesn't block your event loop.

## The OS keyring

The default backend uses the [`keyring` package](https://pypi.org/project/keyring/), which picks a platform store:

- **macOS:** Keychain.
- **Windows:** Windows Credential Locker.
- **Linux desktop:** Secret Service, such as GNOME Keyring or KWallet.

The SDK stores the entry under the service name `eero-api` and the account name `auth-tokens`. To inspect or delete the entry, use your platform's keyring tool.

Keyring failures are never fatal. A locked keyring or a missing Secret Service raises nothing: a load returns no session, and a save reports failure. The SDK reads back every save, so it also detects a keyring backend that accepts writes but keeps nothing.

:::caution[A keyring that keeps nothing]
If the keyring is the only backend and it doesn't keep a save, the session works **for the current process only**. The SDK logs a `WARNING`, which never includes the token, and sets `client.credentials_persisted` to `False`. The next run asks for a new verification code. On such machines, add a `cookie_file` or switch to file storage.
:::

To detect this case in your own code, check `credentials_persisted` after you log in:

```python title="check_persistence.py"
import asyncio

from eero import EeroClient


async def main() -> None:
    async with EeroClient() as client:
        if not client.is_authenticated:
            await client.login("you@example.com")
            await client.verify(input("Verification code: ").strip())
            if not client.credentials_persisted:
                print("Warning: the session token will be lost when this script exits.")


asyncio.run(main())
```

## The credential file

When you pass `cookie_file`, the SDK stores the session token in a small JSON file:

- The SDK expands `~` and makes the path absolute. There is no default path; you always name the file.
- The SDK creates the parent directory if it doesn't exist.
- The SDK writes to a temporary file with mode `0600` (owner read and write only), syncs it, and then atomically renames it into place. A crash leaves either the old file or the new file, never a partly written file.
- The SDK refuses to write through a symlink at that path.
- The SDK reads back every write to confirm it.

The file holds the session token in plain text. The file mode and the protection of the disk or volume are its only safeguards. Protect the file like a private key.

## The keyring with a file fallback

With `use_keyring=True` and a `cookie_file`, the SDK chains the two backends:

- **Save:** the SDK writes to the keyring first and reads the value back. It writes the file only if the keyring write fails or the keyring didn't keep the token.
- **Load:** the SDK tries the keyring first. If only the file holds a session token, the SDK copies it into the keyring, confirms the copy, and then removes the file copy.
- **Clear:** the SDK clears both backends. It raises an exception only if both fail.

This combination is safe to use on any machine. On a desktop, the session token lives in the keyring. On a server whose keyring doesn't work, it lives in the file.

## Memory only

With `use_keyring=False` and no `cookie_file`, the SDK keeps the session token in memory for the life of the process. Nothing is written to disk, and nothing warns you that the session won't survive the process.

Use this setting on purpose: in tests, in serverless functions, and in jobs that call `set_session_token()` with a fresh secret on every run.

## Recommended settings

| Where your code runs | Construct the client with | Why |
|---|---|---|
| Desktop or laptop | `EeroClient()` | The OS keyring encrypts the token at rest |
| Headless Linux server | `EeroClient(use_keyring=False, cookie_file="/var/lib/myapp/eero.json")` | Most servers have no Secret Service |
| Container | `EeroClient(use_keyring=False, cookie_file="/data/eero.json")` | Mount `/data` as a volume so that the session survives restarts |
| CI pipeline | `EeroClient(use_keyring=False)` plus `set_session_token()` | Seed the token from your CI secret store on every run |
| Serverless function | `EeroClient(use_keyring=False)` plus `set_session_token()` | Nothing persists between invocations |
| You aren't sure | `EeroClient(cookie_file="~/.config/eero/session.json")` | Uses the keyring where it works and the file where it doesn't |

For the `set_session_token()` pattern, see [Non-interactive use and CI](/configuration/authentication/#non-interactive-use-and-ci).

## Use your own secret store

You can't plug your own storage class into `EeroClient` or `EeroAPI`. The SDK always chooses the backend from `use_keyring` and `cookie_file`. The backend classes in `eero.api.auth_storage` are importable, but the clients don't accept them.

To keep the session token somewhere else, such as a cloud secrets manager, move it in and out yourself. Use one of these approaches:

- After you enter the client, read the secret and call `set_session_token(token)`. When you finish, call `clear_session_token()` or `logout()`.
- Before the process starts, sync the secret into a file, and point `cookie_file` at that file.

## Rotate or clear the session token

- **To switch to a session token that you obtained elsewhere,** call `await client.set_session_token(new_token)`.
- **To forget the session locally without contacting Eero,** call `await client.clear_session_token()`.
- **To also end the session on the server,** call `await client.logout()`.
- **To forget the session and reset the preferred network,** call `await client.clear_auth_data()`.

Each of these calls also clears the client's cache, so the client never serves data from the old session to the new one.

## Related

- [Authentication](/configuration/authentication/): log in, log out, and seed a session token.
- [Credential storage on headless machines](/installation/#credential-storage-on-headless-machines): set up file storage during installation.
- [Client options](/configuration/client-options/): every constructor option.
