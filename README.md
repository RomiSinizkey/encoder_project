# Custom Text Encoder / Decoder (Python)

This project implements a custom reversible encoding system for text.

For every valid input:
decode(encode(text)) == text

---

## Requirements

- Python 3.9 or newer
- No external libraries required

---

## How to Run

```bash
python main.py
```

#### You will be asked to:

1.Enter a text string

2.Choose whether to display the full encoding/decoding process

---

### Encoding Rules

The encoding is performed in the following steps:

#### 1.  Character Substitution

- Every vowel (a,e,i,o,u and uppercase versions) is replaced with its ASCII code.

- Every consonant is replaced by the next letter in the English alphabet.
```bash
- b -> c,  z -> a, Z -> A
```

#### 2. Substring Rearrangement

- For every word consisting only of English letters with length greater than 5 (length ≥ 6):

- Split the word into two halves

- If the length is odd, the middle character goes in the first half

- Swap the two halves

#### 3. Index-Based Encoding

- Each character is shifted by its index:

   - new_char = chr(ord(char) + index)

#### 4. Special Symbol Insertion

- Insert the character # after every 3 characters.

- Spaces are preserved and are not counted for this step.

#### 5. Number Encoding

- Only numeric sequences that are not adjacent to letters are encoded.

- Each digit is multiplied by 3 and the result is reversed as a string.

```bash
- 4 -> 12 -> "21"
```
```bash
- 123 -> 369
```
---
# Decoding

Decoding performs the reverse operations in reverse order:

1.Decode numbers

2.Remove #

3.Reverse index shifting

4.Undo word rearrangement

5.Restore ASCII vowels and shift consonants backward

--- 

## Correctness Check

```bash
At the end of execution the program prints:
```
which confirms successful restoration of the original text.