import unicodedata

HOMOGLYPHS = {
    "0": "o", "1": "l", "3": "e", "5": "s", "|": "l",
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
    "і": "i", "ј": "j", "һ": "h", "ԁ": "d", "ԛ": "q", "ԝ": "w",
    "ο": "o", "α": "a", "ρ": "p", "ι": "i", "ν": "v",
}
MULTI = {"rn": "m", "vv": "w", "cl": "d", "nn": "m"}


def label_of(domain):
    domain = domain.strip().lower().rstrip(".")
    first = domain.split(".")[0]
    if first.startswith("xn--"):
        try:
            first = first.encode("ascii").decode("idna")
        except UnicodeError:
            pass
    return first


def suffix_of(domain):
    parts = domain.strip().lower().rstrip(".").split(".")
    return ".".join(parts[1:])


def skeleton(text):
    text = unicodedata.normalize("NFKC", text.lower())
    text = "".join(HOMOGLYPHS.get(ch, ch) for ch in text)
    stripped = "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    for a, b in MULTI.items():
        stripped = stripped.replace(a, b)
    return stripped


def edit_distance_one(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diffs = [i for i in range(len(a)) if a[i] != b[i]]
        if len(diffs) == 1:
            return True
        if len(diffs) == 2:
            i, j = diffs
            return j == i + 1 and a[i] == b[j] and a[j] == b[i]
        return False
    if len(a) > len(b):
        a, b = b, a
    for i in range(len(b)):
        if b[:i] + b[i + 1:] == a:
            return True
    return False


def stands_apart(label, brand):
    start = label.find(brand)
    while start >= 0:
        end = start + len(brand)
        before = start == 0 or not label[start - 1].isalpha()
        after = end == len(label) or not label[end].isalpha()
        multi_token = any(not ch.isalnum() for ch in brand)
        if (before and after) if multi_token else (before or after):
            return True
        start = label.find(brand, start + 1)
    return False


def classify(domain, brand, own_domain):
    domain = domain.strip().lower().rstrip(".")
    if domain == own_domain.lower():
        return None
    brand = brand.lower()
    label = label_of(domain)
    if label == brand:
        return "tld_swap"
    if edit_distance_one(label, brand) or (skeleton(label) == skeleton(brand) and label != brand):
        return "typo_homoglyph"
    if len(label) > len(brand) and stands_apart(domain, brand):
        return "combo"
    return None
