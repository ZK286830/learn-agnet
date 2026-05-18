"""Command-line entry point for calling an OpenAI language model."""

from __future__ import annotations

import argparse
import os
import sys

from openai import OpenAI, OpenAIError


DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.5")
DEFAULT_PROMPT = "用一句话介绍什么是大语言模型。"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Call an OpenAI language model with a prompt.",
    )
    parser.add_argument(
        "prompt",
        nargs="?",
        default=DEFAULT_PROMPT,
        help="Prompt text to send to the model.",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Model name to use. Defaults to {DEFAULT_MODEL!r}.",
    )
    return parser


def call_model(prompt: str, model: str) -> str:
    client = OpenAI()
    response = client.responses.create(
        model=model,
        input=prompt,
    )
    return response.output_text


def main() -> int:
    args = build_parser().parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        print("Missing OPENAI_API_KEY. Set it in your environment before running.", file=sys.stderr)
        return 2

    try:
        print(call_model(args.prompt, args.model))
    except OpenAIError as exc:
        print(f"OpenAI API request failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

