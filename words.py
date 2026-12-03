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
    "sun", "moon", "star", "rain", "snow",
    "wind", "fire", "grass", "stone", "flower",
    "fish", "horse", "milk", "hand", "foot",
    "head", "face", "eye", "nose", "ear",
    "door", "window", "wall", "floor", "room",
    "bed", "desk", "cup", "plate", "spoon",
    "ball", "game", "song", "music", "smile",
    "laugh", "friend", "family", "school", "class",
    "teacher", "student", "pencil", "paper", "letter",
    "number", "story", "movie", "color", "picture",
    "orange", "purple", "black", "white", "small",
    "big", "fast", "slow", "happy", "sad",
    "hot", "cold", "old", "new", "good",
    "bad", "open", "close", "start", "stop",
    "walk", "run", "jump", "swim", "cook",
    "read", "write", "sleep", "work", "play",
]

# Safety check: no duplicates in the dictionary itself.
assert len(WORDS) == len(set(WORDS)), "Dictionary contains duplicate words"