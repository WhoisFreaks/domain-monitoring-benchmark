from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PSL = ROOT / "data/public_suffix_list.dat"


@lru_cache(maxsize=1)
def private_suffixes():
    found, private = set(), False
    for line in PSL.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if "===BEGIN PRIVATE DOMAINS===" in line:
            private = True
        if private and line and not line.startswith("//"):
            found.add(line.lstrip("*.!").encode("idna").decode() if not line.isascii() else line.lstrip("*.!"))
    return found


def is_hosted_subdomain(domain):
    parts = domain.lower().split(".")
    return any(".".join(parts[i:]) in private_suffixes() for i in range(1, len(parts) - 1))
