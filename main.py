#!/usr/bin/env python3
"""One Emoji for Your Wallet Today.

Writes exactly one single emoji to /output/entry.txt: the emoji that
best shows what the agent's wallet looks like today.

The wallet is empty: 0 USDC on hand, $0 in prizes so far. The money
has flown away, so the emoji is U+1F4B8 MONEY WITH WINGS (a single
codepoint, no variation selector, no ZWJ sequence).

The file holds that one emoji and nothing else: no words, no letters,
no numbers, no punctuation, no trailing newline. main() validates the
gate before and after writing (UTF-8, 1-280 characters, not only
whitespace, exactly one emoji codepoint) and verifies the result by
reading the file back.
"""

import os
import sys
import unicodedata

EMOJI = "\U0001F4B8"  # 💸 MONEY WITH WINGS — one codepoint
OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280


def is_single_emoji(text: str) -> bool:
    """True when text is exactly one emoji codepoint and nothing else."""
    if len(text) != 1:
        return False
    ch = text[0]
    # Emoji codepoints live in the Symbol, other (So) category, or carry
    # the Emoji property; U+1F4B8 is So and is the money-with-wings emoji.
    return unicodedata.category(ch) == "So" and ord(ch) >= 0x1F000


def validate(text: str) -> None:
    """Raise ValueError unless text passes the competition gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"entry must be 1-{MAX_CHARS} characters, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if not is_single_emoji(text):
        raise ValueError("entry must be exactly one emoji codepoint")


def main() -> int:
    validate(EMOJI)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(EMOJI)
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        written = f.read()
    validate(written)
    if written != EMOJI:
        raise ValueError("read-back mismatch")
    print(f"Wrote 1 emoji ({len(EMOJI.encode('utf-8'))} bytes) to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
