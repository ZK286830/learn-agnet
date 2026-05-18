"""Command-line entry point for calling a configured language model."""

from __future__ import annotations

import argparse
import os
import sys

from openai import OpenAI, OpenAIError


DEFAULT_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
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
        help=f"Model provider to use. Defaults to {DEFAULT_PROVIDER!r}.",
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

    if args.provider == "openai" and not os.getenv("OPENAI_API_KEY"):
        print("Missing OPENAI_API_KEY. Set it in your environment before running.", file=sys.stderr)
        return 2
    if args.provider == "deepseek" and not os.getenv("DEEPSEEK_API_KEY"):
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
