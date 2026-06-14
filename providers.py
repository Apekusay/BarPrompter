"""
Multi-provider model registry for BarPrompter.

Each provider defines:
  - kind: "anthropic_bedrock" | "anthropic" | "openai"
  - models: selectable model IDs
  - cred_fields: (field_key, prompt_label, is_secret) tuples — collected on first use
  - optional base_url: hardcoded endpoint (DeepSeek)

Credentials are stored in the macOS Keychain under service "BarPrompter",
keyed as "{provider_key}.{field}" (e.g. "bedrock.auth_token").
"""

import keyring

# Trust the macOS system keychain for TLS (the Bedrock proxy presents a
# Salesforce-internal CA chain that lives in the keychain but not in certifi's
# bundle). truststore makes Python's ssl use the same trust store as curl.
try:
    import truststore

    truststore.inject_into_ssl()
except Exception:
    pass


KEYCHAIN_SERVICE = "BarPrompter"


PROVIDERS = {
    "bedrock": {
        "name": "Bedrock Proxy (Anthropic)",
        "kind": "anthropic_bedrock",
        "models": [
            "claude-sonnet-4-5-20250929",
            "claude-opus-4-8",
            "claude-haiku-4-5-20251001",
        ],
        "default_model": "claude-sonnet-4-5-20250929",
        "cred_fields": [
            ("base_url", "Bedrock proxy base URL", False),
            ("auth_token", "Bearer token", True),
        ],
    },
    "anthropic": {
        "name": "Anthropic API (direct)",
        "kind": "anthropic",
        "models": [
            "claude-opus-4-5",
            "claude-sonnet-4-5",
            "claude-haiku-4-5",
        ],
        "default_model": "claude-sonnet-4-5",
        "cred_fields": [
            ("api_key", "Anthropic API key (sk-ant-…)", True),
        ],
    },
    "deepseek": {
        "name": "DeepSeek (original)",
        "kind": "openai",
        "base_url": "https://api.deepseek.com",
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "default_model": "deepseek-chat",
        "cred_fields": [
            ("api_key", "DeepSeek API key", True),
        ],
    },
    "openai_generic": {
        "name": "Generic OpenAI-compatible",
        "kind": "openai",
        "models": ["gpt-4o", "gpt-4o-mini", "gpt-4.1", "gpt-4.1-mini"],
        "default_model": "gpt-4o-mini",
        "cred_fields": [
            ("base_url", "Base URL (e.g. https://api.openai.com/v1)", False),
            ("api_key", "API key", True),
        ],
    },
}

PROVIDER_ORDER = ["bedrock", "anthropic", "deepseek", "openai_generic"]


def _kc_key(provider_key, field):
    return f"{provider_key}.{field}"


def load_creds(provider_key):
    """Returns dict of field -> value, or None if any required field is missing."""
    fields = PROVIDERS[provider_key]["cred_fields"]
    out = {}
    for field, _label, _secret in fields:
        v = keyring.get_password(KEYCHAIN_SERVICE, _kc_key(provider_key, field))
        if not v:
            return None
        out[field] = v
    return out


def save_creds(provider_key, creds):
    for field, value in creds.items():
        keyring.set_password(KEYCHAIN_SERVICE, _kc_key(provider_key, field), value)


def clear_creds(provider_key):
    for field, _label, _secret in PROVIDERS[provider_key]["cred_fields"]:
        try:
            keyring.delete_password(KEYCHAIN_SERVICE, _kc_key(provider_key, field))
        except keyring.errors.PasswordDeleteError:
            pass


def migrate_legacy_bedrock():
    """One-shot migration: old keys 'bedrock_base_url' / 'bedrock_auth_token'
    -> new namespaced 'bedrock.base_url' / 'bedrock.auth_token'."""
    legacy = {
        "base_url": "bedrock_base_url",
        "auth_token": "bedrock_auth_token",
    }
    moved = False
    for new_field, old_key in legacy.items():
        old_val = keyring.get_password(KEYCHAIN_SERVICE, old_key)
        if old_val and not keyring.get_password(KEYCHAIN_SERVICE, _kc_key("bedrock", new_field)):
            keyring.set_password(KEYCHAIN_SERVICE, _kc_key("bedrock", new_field), old_val)
            try:
                keyring.delete_password(KEYCHAIN_SERVICE, old_key)
            except keyring.errors.PasswordDeleteError:
                pass
            moved = True
    return moved


def build_client(provider_key, creds):
    kind = PROVIDERS[provider_key]["kind"]
    if kind == "anthropic_bedrock":
        import anthropic
        # Passing api_key makes the SDK send `Authorization: Bearer <token>` and
        # skip AWS SigV4 signing (which would import botocore — not a dependency
        # and not needed for the bearer-token proxy).
        return anthropic.AnthropicBedrock(
            base_url=creds["base_url"],
            api_key=creds["auth_token"],
            aws_region="us-east-1",
        )
    if kind == "anthropic":
        import anthropic
        return anthropic.Anthropic(api_key=creds["api_key"])
    if kind == "openai":
        try:
            from openai import OpenAI
        except ImportError as e:
            raise RuntimeError(
                "The 'openai' package is required for this provider. "
                "Install it with: pip install openai"
            ) from e
        base_url = creds.get("base_url") or PROVIDERS[provider_key].get("base_url")
        kwargs = {"api_key": creds["api_key"]}
        if base_url:
            kwargs["base_url"] = base_url
        return OpenAI(**kwargs)
    raise ValueError(f"Unknown provider kind: {kind}")


def call_chat(provider_key, client, model, system, user, max_tokens):
    """Single round-trip chat call. Returns the assistant's text content."""
    kind = PROVIDERS[provider_key]["kind"]
    if kind in ("anthropic_bedrock", "anthropic"):
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        for block in response.content:
            if block.type == "text":
                return block.text.strip()
        return ""
    if kind == "openai":
        response = client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return (response.choices[0].message.content or "").strip()
    raise ValueError(f"Unknown provider kind: {kind}")
