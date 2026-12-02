import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=1)
def load_skill_table() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "skills.csv", keep_default_na=False)
    df["aliases"] = df["aliases"].apply(lambda s: [a for a in s.split("|") if a])
    return df


@lru_cache(maxsize=1)
def _compiled_patterns() -> list[tuple[str, str, re.Pattern]]:
    patterns = []
    for row in load_skill_table().itertuples(index=False):
        terms = sorted({row.skill.lower(), *[a.lower() for a in row.aliases]}, key=len, reverse=True)
        body = "|".join(re.escape(t) for t in terms)
        # Boundaries that treat +, #, . as part of a token so "Java" never matches "JavaScript" or "C++" noise.
        pattern = re.compile(rf"(?<![A-Za-z0-9+#.]){'(?:' + body + ')'}(?![A-Za-z0-9+#])", re.IGNORECASE)
        patterns.append((row.skill, row.category, pattern))
    return patterns


def extract_skills(text: str) -> list[dict]:
    """Return [{'name':..., 'category':...}] for every known skill found in the text."""
    found = []
    for name, category, pattern in _compiled_patterns():
        if pattern.search(text):
            found.append({"name": name, "category": category})
    return found


def skill_names(text: str) -> list[str]:
    return [s["name"] for s in extract_skills(text)]
