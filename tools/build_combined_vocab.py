import json
import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader
from nltk.corpus import wordnet as wn

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
INPUTS = {
    "cet6": Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/六级高频500词 - 副本.xlsx"),
    "cet4": Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/四级高频500词.xlsx"),
}
SYNONYM_PDF = Path(r"E:/xwechat_files/wxid_4pdkigdub1do22_1275/msg/file/2026-12/四六级当中常见的同义替换.pdf")


def normalize_word(value):
    word = str(value or "").strip().lower().replace("’", "'")
    word = re.sub(r"\s+", " ", word)
    return word


def unique(values):
    seen = set()
    result = []
    for value in values:
        value = str(value or "").strip()
        key = value.lower()
        if value and key not in seen:
            seen.add(key)
            result.append(value)
    return result


def load_current():
    # Always merge into the original nine-issue snapshot so repeated builds are
    # deterministic and never accumulate generated fields.
    text = (ROOT / "data" / "base-vocabulary.js").read_text(encoding="utf-8")
    payload = re.sub(r"^window\.VOCABULARY\s*=\s*|;\s*$", "", text)
    return json.loads(payload)


def load_sheet(path, level):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(min_row=3, values_only=True):
        word = normalize_word(row[0])
        if not word or not re.fullmatch(r"[a-z][a-z' -]*", word):
            continue
        rows.append({
            "word": word,
            "level": level,
            "frequency": int(row[1]) if isinstance(row[1], (int, float)) else None,
            "meaning": str(row[2] or "").strip(),
            "collocations": unique(re.split(r"[,;，；]\s*", str(row[3] or ""))),
        })
    return rows


def parse_synonyms(path):
    text = "\n".join((page.extract_text() or "") for page in PdfReader(path).pages)
    text = text.replace("„", ",").replace("Ask– —", "Ask —")
    # PDF extraction occasionally joins the final synonym of one row to the
    # next capitalized heading (for example: "flee Say/Tell — inform").
    text = re.sub(r"(?<=[a-z])\s+(?=[A-Z][A-Za-z/ ]{1,20}\s+—)", "\n", text)
    groups = []
    current = None
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip()
        if not line or line.lower() == "common synonyms":
            continue
        match = re.match(r"^([A-Z][A-Za-z/ -]{1,28}?)\s+[—–-]+\s+(.*)$", line)
        if match:
            if current:
                groups.append(current)
            current = [match.group(1).strip(), match.group(2).strip()]
        elif current:
            current[1] += " " + line
    if current:
        groups.append(current)
    output = []
    for head, body in groups:
        synonyms = unique(re.split(r",\s*", body))
        output.append({"headword": normalize_word(head), "synonyms": synonyms})
    return output


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


FUNCTION_WORDS = {
    "prep": {"about", "above", "across", "after", "against", "along", "among", "around", "at", "before", "behind", "below", "beneath", "beside", "between", "beyond", "by", "despite", "during", "except", "for", "from", "in", "inside", "into", "like", "near", "of", "off", "on", "onto", "out", "outside", "over", "past", "since", "through", "throughout", "to", "toward", "under", "underneath", "until", "up", "upon", "with", "within", "without"},
    "conj": {"and", "as", "because", "but", "if", "nor", "once", "or", "since", "so", "than", "that", "though", "unless", "until", "when", "whenever", "where", "whereas", "whether", "while", "yet"},
    "pron": {"all", "another", "any", "anybody", "anyone", "anything", "both", "each", "either", "everybody", "everyone", "everything", "few", "he", "her", "hers", "herself", "him", "himself", "i", "it", "itself", "many", "me", "mine", "most", "much", "myself", "neither", "nobody", "none", "nothing", "one", "other", "ours", "ourselves", "she", "some", "somebody", "someone", "something", "that", "their", "theirs", "them", "themselves", "these", "they", "this", "those", "us", "we", "what", "whatever", "which", "who", "whoever", "whom", "whose", "you", "yours", "yourself", "yourselves"},
    "det": {"a", "an", "the", "my", "your", "his", "her", "its", "our", "their", "this", "that", "these", "those", "some", "any", "each", "every", "either", "neither", "much", "many", "few", "little", "several", "enough", "all", "both", "half", "what", "which", "whose"},
    "modal": {"can", "could", "may", "might", "must", "shall", "should", "will", "would", "ought"},
    "interj": {"ah", "oh", "hey", "hello", "hi", "wow", "well", "yes", "no"},
}


def infer_pos(word, meaning):
    text = str(meaning or "").lower()
    found = []
    if re.search(r"(^|[；;，,\s])adv\.?", text):
        found.append("adv")
    if re.search(r"(^|[；;，,\s])adj\.?", text):
        found.append("adj")
    if re.search(r"(^|[；;，,\s])v[ti]?\.?", text):
        found.append("verb")
    if re.search(r"(^|[；;，,\s])n\.?", text):
        found.append("noun")
    for pos, entries in FUNCTION_WORDS.items():
        if word in entries:
            found.append(pos)
    if " " in word or "-" in word:
        found.append("phrase")
    wn_map = {"n": "noun", "v": "verb", "a": "adj", "s": "adj", "r": "adv"}
    try:
        for synset in wn.synsets(word.replace(" ", "_")):
            mapped = wn_map.get(synset.pos())
            if mapped:
                found.append(mapped)
    except LookupError:
        pass
    return unique(found) or ["other"]


def generated_learning_content(word, pos):
    if pos == "noun":
        return {
            "collocations": [f"the {word}", f"an important {word}"],
            "example": f"The {word} became an important topic in the discussion.",
            "translation": f"“{word}”成为讨论中的一个重要话题。",
        }
    if pos == "verb":
        return {
            "collocations": [f"{word} the problem", f"{word} effectively"],
            "example": f"The new plan may {word} the way people work.",
            "translation": f"这项新计划可能会{word}人们的工作方式。",
        }
    if pos == "adj":
        return {
            "collocations": [f"be {word}", f"a {word} result"],
            "example": f"The result was {word} enough to attract attention.",
            "translation": f"这个结果十分{word}，因而引起了关注。",
        }
    if pos == "adv":
        return {
            "collocations": [f"respond {word}", f"change {word}"],
            "example": f"The team responded {word} to the unexpected change.",
            "translation": f"团队{word}地应对了这一意外变化。",
        }
    return {
        "collocations": [f"the word {word}", f"use {word} in context"],
        "example": f"The word “{word}” often appears in formal English.",
        "translation": f"“{word}”这个词经常出现在正式英语中。",
    }


base = load_current()
by_word = {}
for item in base:
    word = normalize_word(item.get("word"))
    if not word:
        continue
    if word not in by_word:
        item["word"] = word
        item["levels"] = unique(item.get("levels", []) + ["cet6"])
        item["sources"] = unique(item.get("sources", []) + ([f"第 {item.get('issue')} 期"] if item.get("issue") else []))
        item["frequencies"] = item.get("frequencies", {})
        item["collocations"] = unique(item.get("collocations", []))
        item["synonyms"] = unique(item.get("synonyms", []))
        item["confusables"] = unique(item.get("confusables", []))
        by_word[word] = item
    else:
        keep = by_word[word]
        keep["detail"] = (keep.get("detail", "") + " " + item.get("detail", "")).strip()
        keep["sources"] = unique(keep["sources"] + [f"第 {item.get('issue')} 期"])

sheet_rows = []
for level, path in INPUTS.items():
    sheet_rows.extend(load_sheet(path, level))

for row in sheet_rows:
    word = row["word"]
    item = by_word.get(word)
    if item is None:
        item = {
            "word": word,
            "meaning": row["meaning"],
            "detail": "",
            "frequency": row["frequency"],
            "issue": 0,
            "page": None,
            "levels": [],
            "sources": [],
            "frequencies": {},
            "collocations": [],
            "synonyms": [],
            "confusables": [],
        }
        by_word[word] = item
    if (not item.get("meaning") or item.get("meaning") == "释义待补充") and row["meaning"]:
        item["meaning"] = row["meaning"]
    item["levels"] = unique(item.get("levels", []) + [row["level"]])
    item["sources"] = unique(item.get("sources", []) + ["四级高频500词" if row["level"] == "cet4" else "六级高频500词"])
    if row["frequency"] is not None:
        item["frequencies"][row["level"]] = max(row["frequency"], item["frequencies"].get(row["level"], 0))
    item["collocations"] = unique(item.get("collocations", []) + row["collocations"])
    item["frequency"] = max([x for x in [item.get("frequency"), row["frequency"]] if isinstance(x, int)], default=None)

synonym_groups = parse_synonyms(SYNONYM_PDF)
for group in synonym_groups:
    item = by_word.get(group["headword"])
    if item:
        item["synonyms"] = unique(item.get("synonyms", []) + group["synonyms"])
        item["sources"] = unique(item.get("sources", []) + ["四六级常见同义替换"])

curated_groups = [
    ["accept", "except"], ["access", "assess"], ["adapt", "adopt"], ["advice", "advise"],
    ["affect", "effect"], ["aboard", "abroad"], ["assure", "ensure", "insure"],
    ["cite", "site", "sight"], ["complement", "compliment"], ["conscious", "conscientious"],
    ["desert", "dessert"], ["economic", "economical"], ["later", "latter"], ["loose", "lose"],
    ["moral", "morale"], ["personal", "personnel"], ["principal", "principle"],
    ["quiet", "quite"], ["raise", "rise", "arise"], ["stationary", "stationery"],
]
for group in curated_groups:
    present = [word for word in group if word in by_word]
    for word in present:
        by_word[word]["confusables"] = unique(by_word[word].get("confusables", []) + [x for x in present if x != word])

words = sorted(by_word)
for i, word in enumerate(words):
    if len(word) < 4 or " " in word:
        continue
    candidates = []
    for other in words:
        if other == word or len(other) < 4 or " " in other or abs(len(other) - len(word)) > 1:
            continue
        if word[0] != other[0] or edit_distance(word, other) != 1:
            continue
        if other in {word + "s", word + "d", word + "ed"} or word in {other + "s", other + "d", other + "ed"}:
            continue
        candidates.append(other)
    by_word[word]["confusables"] = unique(by_word[word].get("confusables", []) + candidates[:4])

items = list(by_word.values())
items.sort(key=lambda x: (-max(x.get("frequencies", {}).values(), default=x.get("frequency") or 0), x["word"]))
for item in items:
    item["levels"] = sorted(unique(item.get("levels", [])))
    item["sources"] = unique(item.get("sources", []))
    item["collocations"] = unique(item.get("collocations", []))[:8]
    item["synonyms"] = unique(item.get("synonyms", []))[:20]
    item["confusables"] = unique(item.get("confusables", []))[:6]
    item["partsOfSpeech"] = infer_pos(item["word"], item.get("meaning"))
    item["partOfSpeech"] = item["partsOfSpeech"][0]
    generated = generated_learning_content(item["word"], item["partOfSpeech"])
    if not item["collocations"]:
        item["collocations"] = generated["collocations"]
    item["generatedExample"] = generated["example"]
    item["generatedTranslation"] = generated["translation"]

(DIST / "vocabulary.js").write_text("window.VOCABULARY = " + json.dumps(items, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
(DIST / "knowledge.js").write_text("window.SYNONYM_GROUPS = " + json.dumps(synonym_groups, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

original_words = {normalize_word(x.get("word")) for x in base}
cet4_words = {x["word"] for x in sheet_rows if x["level"] == "cet4"}
cet6_words = {x["word"] for x in sheet_rows if x["level"] == "cet6"}
print(json.dumps({
    "original": len(original_words), "cet4_rows": sum(x["level"] == "cet4" for x in sheet_rows),
    "cet4_unique": len(cet4_words), "cet6_rows": sum(x["level"] == "cet6" for x in sheet_rows),
    "cet6_unique": len(cet6_words), "cet4_cet6_overlap": len(cet4_words & cet6_words),
    "new_after_global_dedupe": len(items) - len(original_words), "combined_unique": len(items),
    "synonym_groups": len(synonym_groups), "matched_synonym_heads": sum(g["headword"] in by_word for g in synonym_groups),
    "with_collocations": sum(bool(x["collocations"]) for x in items),
    "with_synonyms": sum(bool(x["synonyms"]) for x in items),
    "with_confusables": sum(bool(x["confusables"]) for x in items),
}, ensure_ascii=False, indent=2))
