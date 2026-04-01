import json
import re
import sys
from pathlib import Path


def make_slug(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-") or "crossword"


def convert_ipuz_to_clean(ipuz_data: dict) -> dict:
    title = ipuz_data.get("title", "Untitled Crossword")
    slug = make_slug(title)

    dimensions = ipuz_data.get("dimensions", {})
    width = dimensions.get("width")
    height = dimensions.get("height")

    solution = ipuz_data.get("solution", [])
    block_symbol = ipuz_data.get("block", "#")
    clues = ipuz_data.get("clues", {})

    clean_data = {
        "id": slug,
        "slug": slug,
        "title": title,
        "author": ipuz_data.get("author", ""),
        "copyright": ipuz_data.get("copyright", ""),
        "width": width,
        "height": height,
        "grid": solution,
        "clues": {
            "across": [],
            "down": []
        }
    }

    for item in clues.get("Across", []):
        if isinstance(item, list) and len(item) >= 2:
            clean_data["clues"]["across"].append({
                "number": item[0],
                "clue": item[1]
            })

    for item in clues.get("Down", []):
        if isinstance(item, list) and len(item) >= 2:
            clean_data["clues"]["down"].append({
                "number": item[0],
                "clue": item[1]
            })

    return clean_data


def main():
    if len(sys.argv) < 2:
        print("Usage: python convert_ipuz.py input.ipuz [output.json]")
        sys.exit(1)

    input_path = Path(sys.argv[1])

    if not input_path.exists():
        print(f"File not found: {input_path}")
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_path = input_path.with_suffix(".json")

    with input_path.open("r", encoding="utf-8") as f:
        ipuz_data = json.load(f)

    clean_data = convert_ipuz_to_clean(ipuz_data)

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(clean_data, f, ensure_ascii=False, indent=2)

    print(f"Converted {input_path} -> {output_path}")


if __name__ == "__main__":
    main()