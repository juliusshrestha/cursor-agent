# Pokémon Card Analyzer

Analyzes a Pokémon card image using OpenAI's Vision API (`gpt-4o`) and returns
a structured JSON object with card details and a PSA pop-report–style name.

## Output format

```json
{
  "pokemon_name": "Charizard",
  "card_set": "Base Set",
  "set_number": "4/102",
  "year": "1999",
  "rarity": "Holo Rare",
  "card_type": "Basic",
  "psa_name": "1999 Pokemon Game #4 Charizard Holo",
  "condition_notes": "appears clean",
  "confidence": "high"
}
```

If the image is not a Pokémon card the script returns:

```json
{"error": "Not a Pokémon card"}
```

## Requirements

- Python 3.8+
- An [OpenAI API key](https://platform.openai.com/api-keys)

## Setup

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
```

## Usage

```bash
# Local image file
python analyze_card.py path/to/card.jpg

# Publicly accessible URL
python analyze_card.py https://example.com/card.png

# Different model (default is gpt-4o)
python analyze_card.py card.jpg --model gpt-4o-mini
```

The script prints the JSON result to **stdout** and exits with code `0`.
Errors (missing API key, file not found, non-card image) are reported inside
the JSON object under the `"error"` key.
