import json
import re
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]

def load_assignment(path, name):
    text = path.read_text(encoding="utf-8")
    return json.loads(re.sub(rf"^window\.{name}\s*=\s*|;\s*$", "", text))

words = load_assignment(root / "dist/vocabulary.js", "VOCABULARY")
groups = load_assignment(root / "dist/knowledge.js", "SYNONYM_GROUPS")
normalized = [x["word"].strip().lower() for x in words]
duplicates = [word for word, count in Counter(normalized).items() if count > 1]

assert len(words) == len(set(normalized)), duplicates[:20]
assert len(groups) == 96
assert all(x.get("meaning") for x in words)
assert any((x.get("levels") or []) == ["cet4", "cet6"] for x in words)

print(json.dumps({
    "unique_words": len(words),
    "duplicates": len(duplicates),
    "cet4": sum("cet4" in x.get("levels", []) for x in words),
    "cet6": sum("cet6" in x.get("levels", []) for x in words),
    "both_levels": sum(set(["cet4", "cet6"]).issubset(x.get("levels", [])) for x in words),
    "collocations": sum(bool(x.get("collocations")) for x in words),
    "synonyms": sum(bool(x.get("synonyms")) for x in words),
    "confusables": sum(bool(x.get("confusables")) for x in words),
    "synonym_groups": len(groups),
}, ensure_ascii=False, indent=2))

index = {x["word"]: x for x in words}
for word in ["what", "dull", "affect", "recess", "principle"]:
    if word in index:
        item = index[word]
        print("\n", word, json.dumps({k:item.get(k) for k in ["meaning","levels","frequencies","collocations","synonyms","confusables","sources"]}, ensure_ascii=False))
