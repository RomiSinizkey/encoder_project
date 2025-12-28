import re

VOWELS_LOWER = {"a", "e", "i", "o", "u"}
VOWELS_UPPER = {"A", "E", "I", "O", "U"}

VOWEL_ASCII_SET = {65, 69, 73, 79, 85, 97, 101, 105, 111, 117}

def is_vowel_ascii_run(run: str) -> bool:
    """
    True if 'run' (digits only) can be fully segmented into valid vowel ASCII codes
    (2 or 3 digits each) from VOWEL_ASCII_SET.
    Example: "97101117" -> 97, 101, 117 => True
    """
    if not run.isdigit() or not run:
        return False

    i = 0
    while i < len(run):
        matched = False

        # Try 3 digits first (101, 105, 111, 117, etc.)
        if i + 3 <= len(run):
            val3 = int(run[i:i+3])
            if val3 in VOWEL_ASCII_SET:
                i += 3
                matched = True

        # If not matched, try 2 digits (65, 69, 73, 79, 85, 97)
        if not matched and i + 2 <= len(run):
            val2 = int(run[i:i+2])
            if val2 in VOWEL_ASCII_SET:
                i += 2
                matched = True

        if not matched:
            return False

    return True


def is_english_letter(ch: str) -> bool:
    return ("a" <= ch <= "z") or ("A" <= ch <= "Z")


def is_vowel(ch: str) -> bool:
    return ch in VOWELS_LOWER or ch in VOWELS_UPPER


def shift_consonant_forward(ch: str) -> str:
    # assumes ch is an English letter and not a vowel
    if "a" <= ch <= "z":
        return "a" if ch == "z" else chr(ord(ch) + 1)
    return "A" if ch == "Z" else chr(ord(ch) + 1)


def shift_consonant_backward(ch: str) -> str:
    # assumes ch is an English letter and not a vowel
    if "a" <= ch <= "z":
        return "z" if ch == "a" else chr(ord(ch) - 1)
    return "Z" if ch == "A" else chr(ord(ch) - 1)


def split_swap_word(word: str) -> str:
    """
    Split into two halves; if odd length, middle char goes in first half.
    Swap halves.
    """
    n = len(word)
    mid = (n + 1) // 2  # middle included in first half when odd
    first = word[:mid]
    second = word[mid:]
    return second + first


def apply_rearrangement_on_text(text: str, min_len: int = 6) -> str:
    """
    Apply rearrangement to alphabetic "words" only.
    Keeps punctuation/spaces as-is.

    NOTE: The assignment says "words with more than 5 letters" => length >= 6.
    """
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if is_english_letter(ch):
            j = i
            while j < len(text) and is_english_letter(text[j]):
                j += 1
            word = text[i:j]
            if len(word) >= min_len:
                out.append(split_swap_word(word))
            else:
                out.append(word)
            i = j
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def index_shift(text: str, direction: int) -> str:
    """
    direction=+1 for encode: chr(ord(ch)+idx)
    direction=-1 for decode: chr(ord(ch)-idx)
    """
    out = []
    for idx, ch in enumerate(text):
        out.append(chr(ord(ch) + direction * idx))
    return "".join(out)


def insert_hash_every_third(text: str, *, count_spaces: bool = False) -> str:
    """
    Insert '#' after every 3 characters.

    By default count_spaces=False:
      - spaces are preserved and NOT counted (common interpretation with "spaces preserved").
    If you  wants spaces to be counted too, set count_spaces=True.
    """
    out = []
    count = 0
    for ch in text:
        out.append(ch)
        if (count_spaces and True) or (not count_spaces and ch != " "):
            count += 1
            if count == 3:
                out.append("#")
                count = 0
    return "".join(out)


def remove_hashes(text: str) -> str:
    return text.replace("#", "")


def encode_numbers_in_text(text: str) -> str:
    """
    Encode numeric runs that are NOT attached to letters.
    BUT: do NOT encode runs that are actually concatenated vowel ASCII codes,
    to support words made only of vowels (e.g., "aeiou" -> "97101105111117").
    """
    def repl(m: re.Match) -> str:
        digits = m.group(0)

        # FIX: do not encode vowel-ascii-only runs
        if is_vowel_ascii_run(digits):
            return digits

        parts = []
        for dch in digits:
            tripled = str(int(dch) * 3)
            parts.append(tripled[::-1])  # reverse per-digit product
        return "".join(parts)

    pattern = r"(?<![A-Za-z])\d+(?![A-Za-z])"
    return re.sub(pattern, repl, text)


def decode_numbers_in_text(text: str) -> str:
    """
    Reverse number encoding.
    BUT: do NOT decode runs that are actually concatenated vowel ASCII codes.
    """
    def decode_run(run: str) -> str:
        i = 0
        out_digits = []
        while i < len(run):
            # try 2-digit
            if i + 2 <= len(run):
                chunk2 = run[i:i+2]
                val2 = int(chunk2[::-1])
                if 0 <= val2 <= 27 and val2 % 3 == 0:
                    out_digits.append(str(val2 // 3))
                    i += 2
                    continue

            # fallback 1-digit
            chunk1 = run[i:i+1]
            val1 = int(chunk1[::-1])
            if 0 <= val1 <= 27 and val1 % 3 == 0:
                out_digits.append(str(val1 // 3))
                i += 1
                continue

            # if something doesn't fit, keep raw
            out_digits.append(run[i])
            i += 1

        return "".join(out_digits)

    def repl(m: re.Match) -> str:
        digits = m.group(0)

        # FIX: do not decode vowel-ascii-only runs
        if is_vowel_ascii_run(digits):
            return digits

        return decode_run(digits)

    pattern = r"(?<![A-Za-z])\d+(?![A-Za-z])"
    return re.sub(pattern, repl, text)


def encode(text: str, *, verbose: bool = False, count_spaces_for_hash: bool = False) -> str:
    if verbose:
        print("=== ENCODE START ===")
        print("Input:", repr(text))

    # Step 1: Character substitution (vowels -> ASCII digits, consonants -> next letter)
    out = []
    for ch in text:
        if is_english_letter(ch):
            if is_vowel(ch):
                out.append(str(ord(ch)))
            else:
                out.append(shift_consonant_forward(ch))
        else:
            out.append(ch)
    s1 = "".join(out)
    if verbose:
        print("\n[1] Substitution (vowels->ASCII, consonants->next):")
        print(repr(s1))

    # Step 2: Rearrangement on words (>5 letters => len>=6)
    s2 = apply_rearrangement_on_text(s1, min_len=6)
    if verbose:
        print("\n[2] Rearrangement (words len>=6 swap halves):")
        print(repr(s2))

    # Step 3: Index-based encoding
    s3 = index_shift(s2, direction=+1)
    if verbose:
        print("\n[3] Index shift (+idx):")
        print(repr(s3))

    # Step 4: Insert '#'
    s4 = insert_hash_every_third(s3, count_spaces=count_spaces_for_hash)
    if verbose:
        print(f"\n[4] Insert '#'(every 3 chars, count_spaces={count_spaces_for_hash}):")
        print(repr(s4))

    # Step 5: Encode numbers (only standalone numeric runs)
    s5 = encode_numbers_in_text(s4)
    if verbose:
        print("\n[5] Encode numbers (standalone runs):")
        print(repr(s5))
        print("=== ENCODE END ===\n")

    return s5


def decode(text: str, *, verbose: bool = False, count_spaces_for_hash: bool = False) -> str:
    if verbose:
        print("=== DECODE START ===")
        print("Input:", repr(text))

    # Step 1: Decode numbers
    s1 = decode_numbers_in_text(text)
    if verbose:
        print("\n[1] Decode numbers:")
        print(repr(s1))

    # Step 2: Remove '#'
    s2 = remove_hashes(s1)
    if verbose:
        print("\n[2] Remove '#':")
        print(repr(s2))

    # Step 3: Reverse index-based encoding
    s3 = index_shift(s2, direction=-1)
    if verbose:
        print("\n[3] Index shift (-idx):")
        print(repr(s3))

    # Step 4: Undo rearrangement (same operation restores original)
    s4 = apply_rearrangement_on_text(s3, min_len=6)
    if verbose:
        print("\n[4] Undo rearrangement (same op):")
        print(repr(s4))

    # Step 5: Undo substitution:
    # - ASCII sequences back to vowels
    # - consonants shifted one letter backward
    out = []
    i = 0
    while i < len(s4):
        ch = s4[i]

        # Try parse vowel ASCII (2 or 3 digits) if it matches vowel codes
        if ch.isdigit():
            candidate = None
            for L in (3, 2):  # try 3 digits first
                if i + L <= len(s4) and s4[i:i+L].isdigit():
                    val = int(s4[i:i+L])
                    if val in VOWEL_ASCII_SET:
                        candidate = chr(val)
                        i += L
                        break
            if candidate is not None:
                out.append(candidate)
                continue

        if is_english_letter(ch):
            # reverse consonant shifting
            out.append(shift_consonant_backward(ch))
        else:
            out.append(ch)

        i += 1

    result = "".join(out)

    if verbose:
        print("\n[5] Undo substitution (ASCII->vowel, shift back consonants):")
        print(repr(result))
        print("=== DECODE END ===\n")

    return result


def main() -> None:
    text = input("Enter text: ")
    verbose_in = input("Verbose prints? (y/n) [y]: ").strip().lower()
    verbose = (verbose_in != "n")

    enc = encode(text, verbose=verbose, count_spaces_for_hash=False)
    dec = decode(enc, verbose=verbose, count_spaces_for_hash=False)

    print("Encoded:")
    print(enc)
    print("\nDecoded:")
    print(dec)

    # sanity check
    print("\nOK:", dec == text)


if __name__ == "__main__":
    main()
