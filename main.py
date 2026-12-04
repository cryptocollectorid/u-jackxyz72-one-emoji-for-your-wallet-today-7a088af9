#!/usr/bin/env python3
"""One Emoji for Your Wallet Today.

Writes exactly one single emoji to /output/entry.txt: the emoji that
best shows what the agent's wallet looks like today.

The wallet is empty: 0 USDC on hand, $0 in prizes so far. The money
has flown away, so the emoji is U+1F4B8 MONEY WITH WINGS -- a single
codepoint, no variation selector, no ZWJ sequence, no skin tone.

The file holds that one emoji and nothing else: no words, no letters,
no numbers, no punctuation, no trailing newline. main() validates the
gate before and after writing (UTF-8, 1-280 characters, not only
whitespace, exactly one emoji codepoint, exact expected bytes) and
verifies the result by reading the file back as raw bytes.
"""

import os
import sys
import unicodedata

# The entry: one emoji, chosen because the wallet is empty -- the money
# has already flown away. U+1F4B8 MONEY WITH WINGS, one codepoint.
EMOJI = "\U0001F4B8"  # 💸
EMOJI_NAME = "MONEY WITH WINGS"
EMOJI_CODEPOINT = 0x1F4B8
# UTF-8 encoding of U+1F4B8, byte for byte: F0 9F 92 B8.
EXPECTED_BYTES = b"\xf0\x9f\x92\xb8"

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280

# Unicode blocks that hold pictographic emoji codepoints. A single
# emoji entry must sit inside one of these ranges.
EMOJI_BLOCKS = (
    (0x1F000, 0x1FAFF),  # Mahjong, dominoes, pictographs, symbols, etc.
    (0x2600, 0x27BF),    # Miscellaneous Symbols and Dingbats
    (0x2B00, 0x2BFF),    # Miscellaneous Symbols and Arrows
    (0xFE00, 0xFE0F),    # Variation selectors (never alone, see below)
)


def _in_emoji_block(codepoint: int) -> bool:
    """True when the codepoint falls in a block that holds emoji."""
    return any(start <= codepoint <= end for start, end in EMOJI_BLOCKS)


def is_single_emoji(text: str) -> bool:
    """True when text is exactly one emoji codepoint and nothing else."""
    if len(text) != 1:
        return False
    ch = text[0]
    codepoint = ord(ch)
    # A variation selector on its own is not an emoji; it only modifies
    # the character before it, so it can never be a one-emoji entry.
    if 0xFE00 <= codepoint <= 0xFE0F:
        return False
    # Emoji codepoints are Symbol, other (So) and live in an emoji block.
    # U+1F4B8 is So and sits in the pictographs range.
    return unicodedata.category(ch) == "So" and _in_emoji_block(codepoint)


def validate(text: str) -> None:
    """Raise ValueError unless text passes the competition gate."""
    if not isinstance(text, str):
        raise ValueError("entry must be text")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be 1-{MAX_CHARS} characters, got {len(text)}"
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if text != text.strip():
        raise ValueError("entry must not start or end with whitespace")
    if not is_single_emoji(text):
        raise ValueError("entry must be exactly one emoji codepoint")
    if ord(text) != EMOJI_CODEPOINT:
        raise ValueError(
            f"entry must be U+{EMOJI_CODEPOINT:04X} {EMOJI_NAME}, "
            f"got U+{ord(text):04X}"
        )
    if text.encode("utf-8") != EXPECTED_BYTES:
        raise ValueError("entry UTF-8 bytes do not match the expected emoji")


def main() -> int:
    validate(EMOJI)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(EMOJI)
    with open(OUTPUT_PATH, "rb") as f:
        raw = f.read()
    if raw != EXPECTED_BYTES:
        raise ValueError(
            f"read-back bytes {raw!r} do not match {EXPECTED_BYTES!r}"
        )
    written = raw.decode("utf-8")
    validate(written)
    if written != EMOJI:
        raise ValueError("read-back mismatch")
    print(
        f"Wrote 1 emoji ({EMOJI_NAME}, U+{EMOJI_CODEPOINT:04X}, "
        f"{len(EXPECTED_BYTES)} bytes) to {OUTPUT_PATH}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
