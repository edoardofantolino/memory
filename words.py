"""Word dictionary for the 15 Words game.

Only short, common, concrete English words of similar difficulty.
This is a 20-word test list: extend it to 100+ words later, keeping the
same level of difficulty (no rare or long words).
"""

WORDS: list[str] = [
    "dog", "cat", "book", "brown", "yellow",
    "tree", "house", "water", "chair", "apple",
    "green", "table", "bird", "river", "bread",
    "cloud", "phone", "road", "light", "shoe",
]

# Safety check: no duplicates in the dictionary itself.
assert len(WORDS) == len(set(WORDS)), "Dictionary contains duplicate words"