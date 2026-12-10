#!/usr/bin/env python3
"""Apply tools/qa_fixes.py to qa/index.html (+ FAQPage JSON-LD) and refresh data/qa_clean.json copy."""
import json, html, re, sys, os, hashlib
sys.path.insert(0, os.path.dirname(__file__))
import qa_fixes as F
from qi_sources import S
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_JSON = sys.argv[1]
r = json.load(open(SRC_JSON, encoding="utf-8"))
page = open(os.path.join(ROOT, "qa/index.html"), encoding="utf-8").read()
TITLES = {}
import importlib
for m in ("qi_part1", "qi_part2", "qi_part3"):
    for p in importlib.import_module(m).PAGES: TITLES[p["slug"]] = p["h1"]
changed = 0
for i, x in enumerate(r):
    old = x["answer"]; new = old
    if i in F.FULL: new = F.FULL[i][0]
    for o, n in F.EDIT.get(i, []):
        assert new.count(o) == 1, (i, o[:50]); new = new.replace(o, n)
    keys = (F.FULL[i][1] if i in F.FULL else []) + [k for k in F.SRC.get(i, []) if not (i in F.FULL and k in F.FULL[i][1])]
    for k in keys: assert k in S, k
    extra = ""
    if keys:
        extra += '<span class="qa-src">Sources: ' + "; ".join('<a href="%s" rel="noopener" target="_blank">%s</a>' % (html.escape(S[k][1], quote=True), html.escape(S[k][0])) for k in keys) + "</span>"
    if i in F.LINK:
        extra += '<span class="qa-src">Sourced answers: <a href="/questions/%s">%s</a></span>' % (F.LINK[i], html.escape(TITLES[F.LINK[i]]))
    if new == old and not extra: continue
    pat = '<div class="qa-answer-inner">' + old + '</div>'
    assert page.count(pat) == 1, i
    page = page.replace(pat, '<div class="qa-answer-inner">' + new + extra + '</div>')
    x["answer"] = new; x["answer_chars"] = len(new)
    x["content_hash"] = hashlib.sha256((x["question"] + new).encode()).hexdigest()[:16]
    changed += 1
# JSON-LD FAQPage: rebuild first 10 entries from the updated answers
m = re.search(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@type":"FAQPage".*?)</script>', page, re.S)
ld = json.loads(m.group(1))
for e in ld["mainEntity"]:
    for x in r:
        if x["question"] == e["name"]: e["acceptedAnswer"]["text"] = x["answer"]
page = page.replace(m.group(1), json.dumps(ld, ensure_ascii=False, separators=(",", ":")))
# CSS + notice (idempotent)
if ".qa-src" not in page:
    page = page.replace("</style>", ".qa-src { display:block; margin-top:8px; font-size:0.82rem; color:var(--text-light); }\n.qa-src a { color:var(--secondary); }\n.qa-notice { background:#f4f6f8; border-left:4px solid #0b3c5d; padding:12px 16px; margin:12px 0 18px; border-radius:4px; font-size:0.9rem; }\n</style>", 1)
NOTE = '<div class="qa-notice"><strong>Read this first.</strong> These are general educational answers. Where an answer lists sources, the claim rests on them; a link to a sourced answer page is shown where one exists. We removed price, percentage and timeframe figures we could not source, because they vary by carrier and policy. For answers built from cited veterinary, university, government and court sources, see <a href="/questions/">Sourced Q&amp;A</a>. This is not insurance, legal or tax advice.</div>'
if "qa-notice\"><strong>" not in page:
    page = page.replace("<h1>Questions &amp; Answers</h1>", "<h1>Questions &amp; Answers</h1>\n" + NOTE, 1)
json.dump(r, open(SRC_JSON, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
open(os.path.join(ROOT, "qa/index.html"), "w", encoding="utf-8").write(page)
print("changed", changed)
