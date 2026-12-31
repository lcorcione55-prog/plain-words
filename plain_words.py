#!/usr/bin/env python3
"""Point out hard-to-read sentences and wordy phrases."""
import argparse
import re

SIMPLER = {
    "utilize": "use", "in order to": "to", "due to the fact that": "because",
    "at this point in time": "now", "prior to": "before", "subsequent to": "after",
    "commence": "start", "terminate": "end", "facilitate": "help",
    "in the event that": "if", "with regard to": "about", "a large number of": "many",
    "is able to": "can", "endeavor": "try", "ascertain": "find out",
}


def syllables(word):
    word = word.lower()
    count = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e") and not word.endswith("le") and count > 1:
        count -= 1
    return max(count, 1)


def analyze(text, max_words=25):
    text = re.sub(r"\b(e\.g|i\.e|Mr|Mrs|Dr|etc)\.", lambda m: m[1].replace(".", ""), text)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        return None
    ease = (206.835 - 1.015 * len(words) / len(sentences)
            - 84.6 * sum(map(syllables, words)) / len(words))
    long = [s for s in sentences if len(re.findall(r"[A-Za-z']+", s)) > max_words]
    flat = " ".join(text.lower().split())
    wordy = {p: s for p, s in SIMPLER.items() if re.search(rf"\b{p}\b", flat)}
    return {"ease": round(ease, 1), "words": len(words), "long": long, "wordy": wordy}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--max-words", type=int, default=25)
    args = parser.parse_args()
    with open(args.file, encoding="utf-8-sig", errors="replace") as f:
        result = analyze(f.read(), args.max_words)
    if not result:
        print("No words found.")
        return
    print(f"{result['words']} words. Reading ease {result['ease']} (60 or more is plain English).")
    for sentence in result["long"]:
        print(f"\nLong sentence:\n  {' '.join(sentence.split())}")
    for phrase, simpler in result["wordy"].items():
        print(f'\n"{phrase}" -> try "{simpler}"')


if __name__ == "__main__":
    main()
