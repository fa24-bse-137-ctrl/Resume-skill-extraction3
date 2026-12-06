"""Skill extraction: (1) regex dictionary matching, (2) spaCy PhraseMatcher, (3) combined.

Both extractors return {skill: {"group", "count", "methods"}}.
Spans that are strictly contained in a longer matched span (e.g. 'SQL' inside
'SQL Server') are dropped so nested skills are not double counted.
"""
import re
from collections import defaultdict

from skills_db import SKILLS, EXTRA_RULES, EXTRA_PATTERNS

_LEFT = r"(?<![A-Za-z0-9+#])"
_RIGHT = r"(?![A-Za-z0-9+#]|\.[A-Za-z0-9])"


def _alias_regex(alias: str) -> str:
    parts = [re.escape(p) for p in re.split(r"[\s\-]+", alias) if p]
    body = r"[\s\-]+".join(parts)
    if alias[-1].isalpha() and len(alias) >= 4:
        body += r"(?:s|es)?"
    return body


def _compile_all():
    compiled = {}
    for name, info in SKILLS.items():
        rules = EXTRA_RULES.get(name, {})
        aliases = sorted(info["aliases"], key=len, reverse=True)
        body = "|".join(_alias_regex(a) for a in aliases)
        pat = _LEFT + f"(?:{body})" + _RIGHT
        if "neg_after" in rules:
            pat += f"(?!\\s*{rules['neg_after']})"
        flags = 0 if info["case_sensitive"] else re.IGNORECASE
        compiled[name] = [re.compile(pat, flags)]
    for name, pat in EXTRA_PATTERNS.items():
        compiled[name].append(re.compile(pat))
    return compiled


_COMPILED = _compile_all()
# lone words that are skills only when not preceded by these (checked manually)
_NEG_BEFORE = {"Microsoft Excel": re.compile(r"(?:\bto|\bcan|\bwill)\s+$", re.I),
               "Lean": re.compile(r"(?:\bto|\band|\bon|\ba)\s+$", re.I)}


def _drop_nested(spans):
    """spans: list of (start, end, skill). Remove spans strictly inside a longer span of another skill."""
    keep = []
    for s in spans:
        nested = any(o is not s and o[2] != s[2] and o[0] <= s[0] and s[1] <= o[1] and (o[1] - o[0]) > (s[1] - s[0])
                     for o in spans)
        if not nested:
            keep.append(s)
    return keep


def _collect(spans, method):
    out = defaultdict(lambda: {"count": 0, "methods": set()})
    for _, _, skill in spans:
        out[skill]["count"] += 1
        out[skill]["methods"].add(method)
    return {k: {"group": SKILLS[k]["group"], "count": v["count"], "methods": sorted(v["methods"])}
            for k, v in out.items()}


# --------------------------------------------------------------------- regex
def regex_spans(text: str):
    spans = []
    for skill, pats in _COMPILED.items():
        for p in pats:
            for m in p.finditer(text):
                nb = _NEG_BEFORE.get(skill)
                if nb and nb.search(text[max(0, m.start() - 12):m.start()]):
                    continue
                spans.append((m.start(), m.end(), skill))
    return _drop_nested(spans)


def extract_regex(text: str):
    return _collect(regex_spans(text), "dictionary")


# --------------------------------------------------------------------- spaCy
class SpacyMatcher:
    """spaCy PhraseMatcher on lowercase tokens + lemmas (lemma matching needs en_core_web_sm).

    Token boundaries come from spaCy's tokenizer, so 'Java' never matches inside 'JavaScript';
    lemma matching lets 'managing projects' / 'forecasted' hit dictionary entries."""

    def __init__(self):
        import spacy
        from spacy.matcher import PhraseMatcher
        self.nlp, self.mode = self._load(spacy)
        self.matchers = [PhraseMatcher(self.nlp.vocab, attr="LOWER")]
        if self.mode == "lemma":
            self.matchers.append(PhraseMatcher(self.nlp.vocab, attr="LEMMA"))
        for skill, info in SKILLS.items():
            variants = set()
            for a in info["aliases"]:
                variants |= {a.lower(), a.lower().replace("-", " "), a.lower().replace(" ", "-")}
            variants = sorted(variants)
            self.matchers[0].add(skill, [self.nlp.make_doc(v) for v in variants])
            if self.mode == "lemma":
                self.matchers[1].add(skill, list(self.nlp.pipe(variants)))

    @staticmethod
    def _load(spacy):
        try:
            return spacy.load("en_core_web_sm", disable=["parser", "ner"]), "lemma"
        except Exception:
            try:
                from spacy.cli import download
                download("en_core_web_sm")
                return spacy.load("en_core_web_sm", disable=["parser", "ner"]), "lemma"
            except Exception:
                nlp = spacy.blank("en")
                return nlp, "lower"

    def spans(self, text: str):
        self.nlp.max_length = max(self.nlp.max_length, len(text) + 10)
        doc = self.nlp(text.lower())
        found = set()
        for m in self.matchers:
            for mid, s, e in m(doc):
                found.add((doc[s].idx, doc[e - 1].idx + len(doc[e - 1]), self.nlp.vocab.strings[mid]))
        return _drop_nested(sorted(found))

    def extract(self, text: str):
        return _collect(self.spans(text), "spacy")


# --------------------------------------------------------------------- combined
def merge(*results):
    out = {}
    for r in results:
        for skill, info in r.items():
            if skill not in out:
                out[skill] = {"group": info["group"], "count": info["count"], "methods": list(info["methods"])}
            else:
                out[skill]["count"] = max(out[skill]["count"], info["count"])
                out[skill]["methods"] = sorted(set(out[skill]["methods"]) | set(info["methods"]))
    return out


def group_skills(found: dict):
    groups = defaultdict(list)
    for skill, info in found.items():
        groups[info["group"]].append((skill, info["count"]))
    return {g: sorted(v, key=lambda x: -x[1]) for g, v in sorted(groups.items(), key=lambda kv: -sum(c for _, c in kv[1]))}


def mask_skills(text: str) -> str:
    """Blank out every dictionary skill mention (used for context-based skill inference)."""
    spans = sorted(regex_spans(text))
    out, last = [], 0
    for s, e, _ in spans:
        if s >= last:
            out.append(text[last:s]); out.append(" "); last = e
    out.append(text[last:])
    return "".join(out)
