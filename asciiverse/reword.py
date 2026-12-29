#!/usr/bin/env python3
"""Rewords the breeding terms of the data pack, the themes, the format
reference and the tests that name them: "arousal" is "nesting", "receptivity"
is "fondness", the pulse "bred" is "nested", the level `receptive` is
`fond_enough`. Only words change, never IDs or
numbers, so a seed gives the same world as upstream's game.

  python3 -I asciiverse/reword.py [FOLDER]     from the repository's root

Run it again after an upstream merge (take upstream's side of a conflict in
these files first); a second run changes nothing. The words in the program's
own code (src/) are changed by hand. crates/terra-tui/tests/plain_words.rs
fails if an old word still shows. Words left over in data/ are listed.
"""
import pathlib
import re
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")

# Whole sentences first: tooltips (`about`) and the comments beside them.
PHRASES = {
    "data/chemicals.ron": [
        ("the drive to breed: rises while it's fertile, and laying or fathering an egg ends it",
         "the urge to nest: rises while it's fertile, and having an egg ends it"),
        ("and leads her to breed alone", "and leads her to nest alone"),
        ("rises when she's danced for and dances back, and she mates once it's high enough",
         "rises when she's danced for and dances back, and once it's high enough the pair can have an egg"),
        ("// The drive to breed", "// The drive to nest"),
        ("leads a female to breed alone", "leads a female to nest alone"),
        ("a pair can mate only once", "a pair can have an egg only once"),
    ],
    "data/loci.ron": [("laid an egg or fathered one", "had an egg")],
    "data/brain_io.ron": [
        ("how aroused it is", "how keen to nest it is"),
        ("and how\n    // receptive.", "and how\n    // fond."),
    ],
    "data/physiology.ron": [
        ("for one breeding\n    // alone", "for one nesting\n    // alone"),
        ("female can breed alone", "female can nest alone"),
        ("A pair can mate\n", "A pair can have an egg\n"),
    ],
    "data/genomes/starter.ron": [
        ("lays an egg or fathers one", "has an egg"),
        ("wants to breed alone", "wants to nest alone"),
        ("calls for a mate before", "calls for a partner before"),
        ("make a female receptive\n        // enough to mate", "make a female fond\n        // enough to have an egg"),
        ("unless it's\n        // aroused with", "unless it's\n        // keen to nest with"),
        ("An aroused sprite dances for an\n        // aroused one it knows well",
         "A sprite keen to nest dances for\n        // another it knows well"),
        ("An aroused sprite", "A sprite keen to nest"),
        ("looks receptive", "looks fond"),
        ("Arousal leads to mating with", "Nesting leads to pairing with"),
        ("shows it's aroused too", "shows it's keen to nest too"),
        ("isn't receptive", "isn't fond"),
        ("Mating works only", "Pairing works only"),
        ("and she receptive enough", "and she fond enough"),
        ("verb: Mate,", "verb: Pair,"),
        ("verb: BreedAlone,", "verb: NestAlone,"),
    ],
    "docs/reference/chemicals.md": [
        ("to breed alone (the built-in", "to nest alone (the built-in"),
        ("lead a female to breed alone", "lead a female to nest alone"),
        ("a pair can mate only", "a pair can have an egg only"),
    ],
    "docs/reference/loci.md": [("which a mate may choose by", "which a partner may choose by")],
    "docs/reference/brain-io.md": [("`Mate`, `BreedAlone`", "`Pair`, `NestAlone`")],
    "docs/reference/physiology.md": [
        ("lets her breed alone", "lets her nest alone"),
        ("for a pair to mate", "for a pair to have an egg"),
        ("only after a Mate,", "only after a Pair,"),
        ("to reach to breed alone", "to reach to nest alone"),
        ("lets a fertile female breed alone", "lets a fertile female nest alone"),
    ],
    "docs/reference/themes.md": [("crowded, aroused or anxious", "crowded, keen to nest or anxious")],
}
# Then the names, as data and prose write them.
NAMES = [
    (r"\btarget_arousal\b", "target_nesting"), (r"\barousal\b", "nesting"),
    (r"\bArousal\b", "Nesting"),
    (r"\btarget_receptivity\b", "target_fondness"), (r"\breceptivity\b", "fondness"),
    (r"\bReceptivity\b", "Fondness"),
    (r'(["`])bred(["`])', r"\1nested\2"),
    (r"(?<=breeding\.)receptive\b", "fond_enough"), (r"\breceptive(?=`|: \d)", "fond_enough"),
]
# In the tests only names in quotes: their own words are not the game's.
QUOTED = [
    (r'(?<=")target_arousal(?=\\?")', "target_nesting"),
    (r'(?<=")arousal(?=\\?"| {3}| → )', "nesting"),
    (r'(?<=")target_receptivity(?=\\?")', "target_fondness"),
    (r'(?<=")receptivity(?=\\?")', "fondness"),
    (r'(?<=")bred(?=\\?")', "nested"),
    (r'(?<="breeding\.)receptive(?=")', "fond_enough"), (r'(?<=")receptive(?=: )', "fond_enough"),
]


def files():
    for folder in ("data", "themes", "docs/reference"):
        yield from ((p, NAMES) for p in sorted((root / folder).rglob("*.*")))
    for crate in ("terra-sim", "terra-tui"):
        yield from ((p, QUOTED) for p in sorted((root / "crates" / crate / "tests").rglob("*.rs"))
                    if p.name != "plain_words.rs")
    # Tests inside src/.
    for name in ("terra-sim/src/biochem.rs", "terra-sim/src/brain.rs", "terra-tui/src/inspector/tests.rs"):
        yield root / "crates" / name, QUOTED


changed = 0
for path, rules in files():
    old = new = path.read_text(encoding="utf-8")
    for before, after in PHRASES.get(path.relative_to(root).as_posix(), []):
        new = new.replace(before, after)
    for pattern, after in rules:
        new = re.sub(pattern, after, new)
    if new != old:
        path.write_text(new, encoding="utf-8", newline="\n")
        changed += 1
print(f"{changed} files changed")

OLD = re.compile(r"arous|receptiv|\bmat(?:e|es|ed|ing)\b|father|breed alone", re.I)
for path in sorted((root / "data").rglob("*.ron")):
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if OLD.search(line):
            print(f"left: {path.relative_to(root)}:{number}: {line.strip()}")
