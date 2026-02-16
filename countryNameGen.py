import random
prefixes = [
    "Wal", "Zar", "Bar", "Tar", "Far", 
    "Bal", "Dor", "Fal", "Gil", "Per",
    "Quin", "Blin", "Drin", "Flin", "Glen", 
    "Berm", "Tarn", "Kern", "Shur", "Klen",
    "Pran", "Quil", "Driz", "Plor", "Blor", 
    "Drim", "Quor", "Brum", "Skar", "Griv", 
    "Flar", "Clon", "Drav", "Sner", "Plun", 
    "Brak", "Frun", "Krav", "Drom", "Flor", 
    "Grun", "Prin", "Glar", "Plav", "Drym", 
    "Blar", "Quir", "Par", "Dar", "Kar",
]

optional_vowel_suffixes = ["land", "say", "way"]

necessary_vowel_suffixes = [
    "gany", "galy", "tany", "taly", "ly",
    "stan", "gola", "bourg", "tria", "ba",
    "lia", "da", "loga", "leo", "dia"
]

vowels = ["a", "e", "i", "o"]


def build_all_names():
    names = set()

    for pre in prefixes:
        # Necessary vowel suffixes
        for suf in necessary_vowel_suffixes:
            for v in vowels:
                names.add((pre + v + suf).capitalize())

        # Optional vowel suffixes
        for suf in optional_vowel_suffixes:
            # With vowel
            for v in vowels:
                names.add((pre + v + suf).capitalize())
            # Without vowel
            names.add((pre + suf).capitalize())

    return sorted(names)


def genNames(n, seed):
    random.seed(seed)  # For reproducibility
    all_names = build_all_names()
    
    if n > len(all_names):
        raise ValueError(f"Maximum unique names is {len(all_names)}")

    random.shuffle(all_names)
    return all_names[:n]
if __name__ == "__main__":
    # This only runs if you execute this file directly
    print(genNames(10, 8))