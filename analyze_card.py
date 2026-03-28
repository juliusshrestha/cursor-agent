#!/usr/bin/env python3
"""
Pokémon Card Analyzer

Analyzes a Pokémon card image using OpenAI's Vision API and returns structured
JSON data including card name, set, rarity, condition, and PSA pop report name.

Usage:
    python analyze_card.py <image_path_or_url>

Environment:
    OPENAI_API_KEY  - Required. Your OpenAI API key.
"""

import sys
import os
import json
import base64
import argparse
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    print(
        json.dumps({"error": "openai package not installed. Run: pip install openai"}),
        file=sys.stderr,
    )
    sys.exit(1)

SYSTEM_PROMPT = (
    "You are a Pokémon card expert. Analyze this card image and return ONLY a valid "
    "JSON object, no markdown, no explanation. Use this structure:\n"
    "{\n"
    '  "pokemon_name": "name",\n'
    '  "card_set": "set name",\n'
    '  "set_number": "e.g. 4/102",\n'
    '  "year": "year",\n'
    '  "rarity": "Common / Holo Rare / etc.",\n'
    '  "card_type": "Basic / Stage 1 / EX / GX / V / VMAX / etc.",\n'
    '  "psa_name": "Exact PSA pop report name, e.g. 1999 Pokemon Game #4 Charizard Holo",\n'
    '  "condition_notes": "Any visible condition issues or \'appears clean\'",\n'
    '  "confidence": "high / medium / low"\n'
    "}\n"
    'If not a Pokémon card, return: {"error": "Not a Pokémon card"}'
)

USER_PROMPT = (
    "Analyze this Pokémon card image and return ONLY the JSON object as described. "
    "Your final assistant message must contain nothing but that single JSON object "
    "(no code fences, no preamble)."
)


def encode_image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_image_media_type(image_path: str) -> str:
    suffix = Path(image_path).suffix.lower()
    media_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    return media_types.get(suffix, "image/jpeg")


def analyze_card(image_source: str, model: str = "gpt-4o") -> dict:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return {"error": "OPENAI_API_KEY environment variable not set"}

    client = OpenAI(api_key=api_key)

    is_url = image_source.startswith("http://") or image_source.startswith("https://")

    if is_url:
        image_content = {
            "type": "image_url",
            "image_url": {"url": image_source, "detail": "high"},
        }
    else:
        if not Path(image_source).exists():
            return {"error": f"Image file not found: {image_source}"}
        b64_data = encode_image_to_base64(image_source)
        media_type = get_image_media_type(image_source)
        image_content = {
            "type": "image_url",
            "image_url": {
                "url": f"data:{media_type};base64,{b64_data}",
                "detail": "high",
            },
        }

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    image_content,
                    {"type": "text", "text": USER_PROMPT},
                ],
            },
        ],
        max_tokens=512,
        temperature=0,
    )

    raw = response.choices[0].message.content.strip()

    # Strip code fences if the model wraps output despite instructions
    if raw.startswith("```"):
        lines = raw.splitlines()
        raw = "\n".join(
            line
            for line in lines
            if not line.strip().startswith("```")
        ).strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"error": "Model returned non-JSON output", "raw": raw}


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a Pokémon card image and output structured JSON."
    )
    parser.add_argument(
        "image",
        help="Path to a local image file or a publicly accessible image URL.",
    )
    parser.add_argument(
        "--model",
        default="gpt-4o",
        help="OpenAI model to use (default: gpt-4o).",
    )
    args = parser.parse_args()

    result = analyze_card(args.image, model=args.model)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
