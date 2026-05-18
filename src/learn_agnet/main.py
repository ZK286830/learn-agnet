"""Command-line entry point for calling a configured language model."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from openai import OpenAI, OpenAIError


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def load_env_file(path: Path = PROJECT_ROOT / ".env") -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def is_configured(value: str | None) -> bool:
    if not value:
        return False
    lowered = value.strip().lower()
    return lowered not in {"your_openai_api_key_here", "your_deepseek_api_key_here"}


def resolve_default_provider() -> str:
    configured_provider = os.getenv("LLM_PROVIDER")
    if configured_provider:
        provider = configured_provider.lower()
        if provider in {"openai", "deepseek"}:
            return provider
    if is_configured(os.getenv("DEEPSEEK_API_KEY")):
        return "deepseek"
    return "openai"


load_env_file()

DEFAULT_PROVIDER = resolve_default_provider()
DEFAULT_OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")
DEFAULT_DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
DEFAULT_DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEFAULT_PROMPT = "用一句话介绍什么是大语言模型。"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Call a configured language model with a prompt.",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default=DEFAULT_PROMPT,
        help="Prompt text to send to the model.",
    )
    parser.add_argument(
        "--provider",
        choices=("openai", "deepseek"),
        default=DEFAULT_PROVIDER,
        help="Model provider to use. Defaults to configured provider, DeepSeek when configured, otherwise OpenAI.",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Model name to use. Defaults depend on the selected provider.",
    )
    return parser


def call_openai(prompt: str, model: str) -> str:
    client = OpenAI()
    response = client.responses.create(
        model=model,
        input=prompt,
    )
    return response.output_text


def call_deepseek(prompt: str, model: str) -> str:
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=DEFAULT_DEEPSEEK_BASE_URL,
    )
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content or ""


def resolve_model(provider: str, model: str | None) -> str:
    if model:
        return model
    if provider == "deepseek":
        return DEFAULT_DEEPSEEK_MODEL
    return DEFAULT_OPENAI_MODEL


def main() -> int:
    args = build_parser().parse_args()
    model = resolve_model(args.provider, args.model)

    if args.provider == "openai" and not is_configured(os.getenv("OPENAI_API_KEY")):
        print(
            "Missing OPENAI_API_KEY. Configure an alternate provider such as DeepSeek, or set OPENAI_API_KEY.",
            file=sys.stderr,
        )
        return 2
    if args.provider == "deepseek" and not is_configured(os.getenv("DEEPSEEK_API_KEY")):
        print("Missing DEEPSEEK_API_KEY. Set it in your environment before running.", file=sys.stderr)
        return 2

    try:
        if args.provider == "deepseek":
            print(call_deepseek(args.prompt, model))
        else:
            print(call_openai(args.prompt, model))
    except OpenAIError as exc:
        print(f"{args.provider} API request failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
