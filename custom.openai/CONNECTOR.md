# OpenAI

- `custom.openai` connects Muse to Joe's OpenAI account through its REST API at `https://api.openai.com/v1`. It authenticates with the registered `api_key` credential and calls only `api.openai.com`.

- The helper is `~/workspace/custom-connectors/custom.openai/bin/openai.py`. It lists models and runs Responses API calls.

- Joe connected it on 2026-12-17 after first choosing OpenRouter, then completing the OpenAI API key page anyway. Access was verified the same night with a models read that returned 83 GPT model ids. API billing is separate from any ChatGPT subscription, and the account credit balance was not verified.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "openai",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.openai.com"]
}
```

- Before the first change in a conversation, prove access with a harmless read:

```text
python3 ~/workspace/custom-connectors/custom.openai/bin/openai.py models --search gpt
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## List models

- List model ids available to the key, optionally filtered by a search word. This only reads data and was verified on 2026-12-17.

```text
python3 ~/workspace/custom-connectors/custom.openai/bin/openai.py models --search <word>
```

## Run a model call

- Send one prompt to a chosen model through the Responses API and print the model, text, usage and response id. This spends Joe's OpenAI API credit, so run it only when Joe asks. A test call to `gpt-6-luna` on 2026-12-17 reached the API and returned HTTP 429 `credit_balance_exhausted`, so the key works but the account had no API credits then.

```text
python3 ~/workspace/custom-connectors/custom.openai/bin/openai.py chat --model <model-id> --prompt <text>
```

- Prefer a cheap model such as `gpt-6-luna` for tests and routine calls, and a stronger model only when the task needs it.

## Recover from errors

- HTTP 401 means the key was rejected. Confirm the helper attached the credential, then reconnect with the saved details if it still fails.

- HTTP 429 can mean rate limits or exhausted API credit. Tell Joe and do not retry in a loop.

- After a failed or timed-out model call, check before retrying, because the first request may have completed and spent credit.

## Limits

- This connector cannot create, delete or reveal API keys, and it cannot read the credit balance. Key and billing management happen in the OpenAI platform dashboard, which Joe opens himself.

- A model appearing in the models list does not prove the account has credit to call it.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
