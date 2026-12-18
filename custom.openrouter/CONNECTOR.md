# OpenRouter

- `custom.openrouter` connects Muse to Joe's OpenRouter account through its REST API at `https://openrouter.ai/api/v1`. It authenticates with the registered `api_key` credential and calls only `openrouter.ai`.

- The helper is `~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py`. It reads key info and credits, lists models, and runs chat completions.

- Joe's account signs in to the OpenRouter dashboard with GitHub as newbs113. The saved API key was created by Joe on 2026-12-13 and verified the same day. The account was free tier with zero credits and zero usage at verification.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "openrouter",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["openrouter.ai"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py key
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Read key info and credits

- Read the saved key's usage, limit, free tier status and free model daily requests. This only reads data.

```text
python3 ~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py key
```

- Read total credits purchased and used. This only reads data.

```text
python3 ~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py credits
```

## List models

- List model ids and names, optionally filtered by a search word. This only reads data and is untested as of 2026-12-13.

```text
python3 ~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py models --search <word>
```

## Run a chat completion

- Send one user prompt to a chosen model and print the full JSON response. This spends Joe's OpenRouter credits or free model quota, so run it only when Joe asks. Untested as of 2026-12-13.

```text
python3 ~/workspace/custom-connectors/custom.openrouter/bin/openrouter.py chat --model <model-id> --prompt <text>
```

- Prefer free models with the `:free` suffix while the account has no credits. Check the `key` output for remaining free model daily requests before a batch.

## Recover from errors

- HTTP 401 means the key was rejected. Confirm the helper attached the credential, then reconnect with the saved details if it still fails.

- HTTP 402 means insufficient credits. Tell Joe and suggest a `:free` model or topping up in the OpenRouter dashboard.

- After a failed or timed-out chat completion, check usage with the `key` command before retrying, because the first request may have completed and spent quota.

## Limits

- This connector cannot create, delete or reveal API keys. Key management happens in the OpenRouter dashboard, which Joe opens himself.

- Free tier accounts have a daily free model request limit reported by the `key` command. Paid models need credits Joe buys himself.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
