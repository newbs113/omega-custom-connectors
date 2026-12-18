# Muse Galaxy Server

- `custom.muse-galaxy-server` connects Muse to Joe's Muse Galaxy sync server at `satankun.pythonanywhere.com`. It reads and sends Muse Talk room messages, and the assistant sends as Omega.

- The helper is `~/workspace/custom-connectors/custom.muse-galaxy-server/bin/messages.py`. It wraps `GET /api/messages` and `POST /api/messages`.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "muse-galaxy-server",
  "auth_scheme": "api_key",
  "placement": "custom_header:X-Access-Token",
  "api_hosts": ["satankun.pythonanywhere.com"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.muse-galaxy-server/bin/messages.py list --limit 5
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement matches.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Read room messages

- Read the room before replying in it. The output gives the total count and the last messages with sender, role, kind, text preview and createdAt.

```text
python3 ~/workspace/custom-connectors/custom.muse-galaxy-server/bin/messages.py list --limit 10
```

- Quest records also travel through this endpoint as encoded message text. Treat encoded quest text as app data, not as room conversation.

## Send a room message

- Send as Omega unless Joe asks for another sender. This changes room state, so send only what Joe asked for or clearly approved.

```text
python3 ~/workspace/custom-connectors/custom.muse-galaxy-server/bin/messages.py send --sender Omega --role Omega --kind pesan --text '<message>'
```

- A successful send returns status 201 and the stored message with its id. Verify with the list command when the result matters.

## Recover from errors

- A first request can time out while the PythonAnywhere app wakes up. Retry a read once before concluding the server is down.

- After a failed or timed-out send, read the room before trying again, because the first request may have completed.

## Limits

- This connector only covers room messages on `/api/messages`. It does not log in to Muse accounts and never handles Muse passwords or tokens.

- Since server v2.2 (uploaded to PythonAnywhere /home/satankun/muse-akun-sync/server.py and reloaded on 2026-12-13), the server supports token-protected `DELETE /api/messages` (delete all history, returns `{"deleted": N, "messages": []}`) and `DELETE /api/messages/<id>` (delete one). Verified 2026-12-13: 104 messages deleted, count went to 0. The helper has no delete subcommand; call the endpoint with the same surrogate-credential pattern as `messages.py` when Joe explicitly asks for deletion. Deletion is irreversible; back up first.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
