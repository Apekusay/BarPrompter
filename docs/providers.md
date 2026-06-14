# BarPrompter — Providers & Models

BarPrompter can talk to four different LLM backends. This doc covers what each provider needs, how credentials are stored, how to switch between them, and how to add a new one.

## Contents

- [The four built-in providers](#the-four-built-in-providers)
- [Picking a provider and model](#picking-a-provider-and-model)
- [Credential storage](#credential-storage)
- [How a model call works](#how-a-model-call-works)
- [Provider-specific setup](#provider-specific-setup)
- [Adding a new provider](#adding-a-new-provider)
- [Cost notes](#cost-notes)
- [Troubleshooting](#troubleshooting)

---

## The four built-in providers

| Key | Name | Wire format | Models shipped in menu |
|---|---|---|---|
| `bedrock` | Bedrock Proxy (Anthropic) | Anthropic Bedrock | `claude-sonnet-4-5-20250929`, `claude-opus-4-8`, `claude-haiku-4-5-20251001` |
| `anthropic` | Anthropic API (direct) | Anthropic | `claude-opus-4-5`, `claude-sonnet-4-5`, `claude-haiku-4-5` |
| `deepseek` | DeepSeek (original) | OpenAI-compatible | `deepseek-chat`, `deepseek-reasoner` |
| `openai_generic` | Generic OpenAI-compatible | OpenAI-compatible | `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `gpt-4.1-mini` |

The active provider drives **every** model call: refining, auto-titling, and auto-categorization. There's no per-feature model — pick one provider/model and it handles all three.

---

## Picking a provider and model

**Menu bar → AI Model ▸** lists all four providers. Each one expands to its model list plus a **"Reset … credentials…"** entry.

- **●** marks the active provider
- **✓** marks the active model

Click any model to switch to it. If credentials for that provider aren't on file yet, you'll be walked through the field prompts. The choice persists in `settings.json` and is restored on next launch.

The active client is invalidated when you switch providers, so the next refine builds a fresh one. Model-only switches (within the same provider) are free — no client rebuild needed.

Built clients are also cached per provider for the lifetime of the session (so a one-off Quick Q&A can target a different provider without disturbing the active one). Switching *back* to a provider you've already used this session reuses its cached client rather than rebuilding it; the cache for a provider is only discarded when you **Reset** that provider's credentials.

---

## Credential storage

All credentials live in the **macOS Keychain** under service `BarPrompter`, namespaced per provider:

```
BarPrompter / bedrock.base_url
BarPrompter / bedrock.auth_token
BarPrompter / anthropic.api_key
BarPrompter / deepseek.api_key
BarPrompter / openai_generic.base_url
BarPrompter / openai_generic.api_key
```

You can audit, edit, or delete any of these via **Keychain Access.app** (search "BarPrompter").

### Legacy migration

The old single-provider build of BarPrompter stored Bedrock credentials under the unprefixed keys `bedrock_base_url` and `bedrock_auth_token`. On every launch, `migrate_legacy_bedrock()` checks for those legacy entries and, if present and not already migrated, copies them to the new namespaced keys (`bedrock.base_url`, `bedrock.auth_token`) and deletes the originals. This is idempotent — running it twice does nothing the second time.

If you upgraded from an old build, your Bedrock setup just keeps working; nothing to do.

### Resetting credentials

- **AI Model → \<provider\> → Reset … credentials…** — re-prompts for that specific provider's fields.
- **Reset access codes…** (top-level menu) — re-prompts for the **currently active** provider only.
- **Wipe everything** — open Keychain Access, search "BarPrompter," delete every match.

---

## How a model call works

Every call funnels through `providers.py:call_chat(provider_key, client, model, system, user, max_tokens)`:

```python
out = call_chat(
    self._provider, self._client, self._model,
    system=SYSTEM_PROMPT,
    user=text,
    max_tokens=1024,
)
```

The function dispatches by provider `kind`:

- **`anthropic_bedrock` / `anthropic`** — uses the `anthropic` SDK's `client.messages.create(...)` and pulls the first `text` block from `response.content`.
- **`openai`** — uses the `openai` SDK's `client.chat.completions.create(...)` and pulls `response.choices[0].message.content`.

The contract returned to callers is **always a single string** — the assistant's text reply, stripped. The dispatch is invisible to the rest of the app.

### Client construction

`build_client(provider_key, creds)` constructs a provider-specific client object:

| Kind | Built object |
|---|---|
| `anthropic_bedrock` | `anthropic.AnthropicBedrock(base_url=..., api_key=<bearer token>, aws_region="us-east-1")` — passing `api_key` makes the SDK send `Authorization: Bearer …` and skip AWS SigV4 |
| `anthropic` | `anthropic.Anthropic(api_key=...)` |
| `openai` | `openai.OpenAI(api_key=..., base_url=...)` (base URL from creds, falling back to the provider's hardcoded one) |

The client is cached on the `App` instance and reused across calls until the user switches providers.

### Lazy imports

The `openai` package is imported only inside `build_client` when an OpenAI-compatible provider is requested. If you never use DeepSeek or `openai_generic`, you don't need `openai` installed — switching to one of those without the package raises a friendly error pointing at `pip install openai` rather than crashing on import.

---

## Provider-specific setup

### Bedrock Proxy (Anthropic)

Designed for users behind a corporate Bedrock proxy that fronts Anthropic models with bearer-token auth.

**Fields prompted on first use:**

1. **Bedrock proxy base URL** — e.g. `https://bedrock-proxy.internal.example.com`. No trailing slash, but the SDK is forgiving either way.
2. **Bearer token** — opaque string. Passed to the SDK as `api_key`, which makes it send the `Authorization: Bearer <token>` header on every request and skip AWS SigV4 signing (which would pull in `botocore` — not a dependency).

Only `aws_region="us-east-1"` is set on the client; no AWS access/secret keys are passed, because the bearer-token proxy handles auth.

**Models** are the plain alias IDs the proxy resolves (no `anthropic.` prefix, no `-v1:0` suffix):

- `claude-sonnet-4-5-20250929` (default)
- `claude-opus-4-8`
- `claude-haiku-4-5-20251001`

If your proxy supports a model not in this list, edit `PROVIDERS["bedrock"]["models"]` in `providers.py`.

### Anthropic API (direct)

Standard `api.anthropic.com`. Single field: an `sk-ant-...` API key.

Models use the simple alias form (e.g. `claude-sonnet-4-5`), which Anthropic's API resolves to the latest snapshot.

### DeepSeek

DeepSeek's hosted API at `api.deepseek.com`. The base URL is hardcoded, so the only field is an API key.

Two models are listed:

- `deepseek-chat` — general-purpose, fast
- `deepseek-reasoner` — slower, includes a reasoning trace before the answer

Pricing is roughly an order of magnitude cheaper than Anthropic — useful for high-volume tinkering.

### Generic OpenAI-compatible

The catch-all. Two fields: a **base URL** and an **API key**. Works against anything that speaks the OpenAI Chat Completions wire format.

**Tested endpoints:**

| Endpoint | Base URL | Notes |
|---|---|---|
| OpenAI | `https://api.openai.com/v1` | Standard `sk-...` key |
| Ollama (local) | `http://localhost:11434/v1` | Any non-empty key (e.g. `"ollama"`) — Ollama ignores it |
| LM Studio (local) | `http://localhost:1234/v1` | Key `"lm-studio"` works |
| OpenRouter | `https://openrouter.ai/api/v1` | Key from openrouter.ai |
| Together | `https://api.together.xyz/v1` | Key from together.ai |
| Groq | `https://api.groq.com/openai/v1` | Key from console.groq.com |
| Fireworks | `https://api.fireworks.ai/inference/v1` | Key from fireworks.ai |
| Mistral | `https://api.mistral.ai/v1` | Key from console.mistral.ai |

**Model strings are passed through verbatim.** The four GPT-4 variants in the menu are just defaults — when you point at, say, Ollama or OpenRouter, those names are wrong. Either:

- Edit `PROVIDERS["openai_generic"]["models"]` in `providers.py` to list the exact model IDs your endpoint accepts (recommended), or
- Pick the closest item in the menu and accept that BarPrompter will pass the GPT-4 string to your endpoint, which will likely error.

For local endpoints (Ollama, LM Studio): make sure the server is running before clicking Refine — there's no health check, just a connection error if it's down.

---

## Adding a new provider

Adding a fifth provider — say, Cohere — is mostly editing `providers.py`:

1. **Add an entry to `PROVIDERS`:**

   ```python
   "cohere": {
       "name": "Cohere",
       "kind": "cohere",  # new kind
       "models": ["command-r-plus", "command-r"],
       "default_model": "command-r-plus",
       "cred_fields": [
           ("api_key", "Cohere API key", True),
       ],
   },
   ```

2. **Add to `PROVIDER_ORDER`** at the position you want it in the menu:

   ```python
   PROVIDER_ORDER = ["bedrock", "anthropic", "deepseek", "openai_generic", "cohere"]
   ```

3. **Implement `build_client`** for the new kind:

   ```python
   if kind == "cohere":
       import cohere
       return cohere.Client(creds["api_key"])
   ```

4. **Implement `call_chat`** for the new kind, returning a stripped assistant string:

   ```python
   if kind == "cohere":
       resp = client.chat(model=model, message=user, preamble=system, max_tokens=max_tokens)
       return (resp.text or "").strip()
   ```

5. **Restart the app.** New provider appears in the **AI Model** submenu, ready to authenticate.

If the provider speaks OpenAI's wire format, you can skip steps 3 and 4 entirely — set `kind: "openai"` and add a `base_url` to the entry (like `deepseek` does), and it just works.

### `cred_fields` cookbook

Each tuple is `(field_key, prompt_label, is_secret)`:

- `field_key` — used as the key in the `creds` dict and in the Keychain entry name (`{provider}.{field}`).
- `prompt_label` — what shows up in the dialog ("API key", "Base URL", "Bearer token", …).
- `is_secret` — currently informational only; both secret and non-secret fields are stored in Keychain. Future versions may use this to mask input.

Field order is the dialog order — base URL first, key second is the conventional layout.

---

## Cost notes

Refines are tiny: ~150 input + ~150 output tokens for the refine itself, plus two small follow-up calls (~50 tokens each) for title + category if you save.

Per-100-refines cost (rough, 2026 prices):

| Provider/model | Input | Output | Per 100 refines (with save) |
|---|---|---|---|
| Anthropic Sonnet 4.5 | $3/M | $15/M | ~$0.05 |
| Anthropic Haiku 4.5 | $1/M | $5/M | ~$0.02 |
| DeepSeek chat | ~$0.27/M | ~$1.10/M | ~$0.005 |
| OpenAI GPT-4o-mini | $0.15/M | $0.60/M | ~$0.003 |
| Local (Ollama / LM Studio) | $0 | $0 | $0 |

For personal use, cost is in the noise on any cloud provider; for hands-on prompt-engineering workflows where you might run hundreds of refines a day, DeepSeek or a local model brings it to effectively free.

---

## Troubleshooting

**"Client init failed" on switching to DeepSeek or `openai_generic`.**
The `openai` package isn't installed. `pip install openai` and try again.

**Refine never completes; busy glyph stuck.**
Either the credentials are wrong or the endpoint is unreachable. Open the provider's submenu → **Reset … credentials…** to re-enter, and verify the base URL is reachable (`curl <base_url>/models` or similar).

**"Client init failed" with a Bedrock proxy.**
Most likely the bearer token is expired or wrong. Reset the Bedrock credentials. If the URL is wrong, the SDK error message usually includes the bad host.

**Switched providers and got a generic error on first refine.**
The cached client wasn't invalidated cleanly — try switching once more, or restart the app. (This shouldn't happen; if it's reproducible, file a bug.)

**"This model isn't supported" from an OpenAI-compatible endpoint.**
The model name in the menu doesn't match what your endpoint accepts. Edit `PROVIDERS["openai_generic"]["models"]` in `providers.py` to the exact strings your provider expects.

**Want to use a model not in any menu list.**
Add it to `PROVIDERS[<key>]["models"]` in `providers.py` and restart. There's no UI for adding ad-hoc model names yet.

---

## See also

- [`library.md`](library.md) — what auto-titling and auto-categorization actually use the model for
- [`skins.md`](skins.md) — how the menu items themselves get their text per-theme
- [`../USAGE.md`](../USAGE.md) — end-user reference
