#!/usr/bin/env python3
"""Build /questions/ sourced Q&A pages for HorseInsurance.ai from tools/qi_*.py data."""
import sys, re, os, json, html
sys.path.insert(0, os.path.dirname(__file__))
from qi_sources import S
import qi_part1, qi_part2, qi_part3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://horseinsurance.ai"
PAGES = qi_part1.PAGES + qi_part2.PAGES + qi_part3.PAGES
CLUSTER_ORDER = ["Coverage types", "Underwriting and exams", "Claims and euthanasia", "Liability and the law", "Breeding and leases", "Disaster and tax"]
e = html.escape

tpl = open(os.path.join(ROOT, "topic/colic-insurance.html"), encoding="utf-8").read().split("\n")
HEAD = "\n".join(tpl[:72]); TOPAD = "\n".join(tpl[72:80]); BOTAD = "\n".join(tpl[96:104]); FOOT = "\n".join(tpl[104:])
assert "<style>" in HEAD and "revive-ad-slot" in TOPAD and "30273" in BOTAD and FOOT.lstrip().startswith("<footer")
EXTRA_CSS = """
  .qa-intro { color:#374151; }
  .toc { background:#f4f6f8; border-radius:6px; padding:0.8rem 1.2rem; margin:1.2rem 0; }
  .toc ol { margin:0.3rem 0 0 1.2rem; } .toc a { color:#1d6fa5; text-decoration:none; }
  .qa-block { margin:1.6rem 0; padding-bottom:1rem; border-bottom:1px solid #e5e7eb; }
  .qa-block h2 { margin-top:0; }
  .src { font-size:0.85rem; color:#4b5563; margin:0.2rem 0 0; }
  .src a { color:#1d6fa5; }
  .gaps { background:#fff8e6; border-left:4px solid #b7791f; padding:0.8rem 1.2rem; margin:1.5rem 0; border-radius:4px; }
  .edu-note { background:#eef5fa; border-left:4px solid #1d6fa5; padding:0.8rem 1.2rem; margin:1.2rem 0; border-radius:4px; font-size:0.92rem; }
  .hub-cluster h2 { border-bottom:2px solid #e5e7eb; padding-bottom:0.3rem; }
  .meta-line { font-size:0.85rem; color:#6b7280; }
"""

def head(title, meta, canon):
    h = HEAD
    h = re.sub(r"<title>.*?</title>", "<title>%s</title>" % e(title), h, 1)
    h = re.sub(r'<meta name="description" content=".*?">', '<meta name="description" content="%s">' % e(meta, quote=True), h, 1)
    h = re.sub(r'<link rel="canonical" href=".*?">', '<link rel="canonical" href="%s">' % canon, h, 1)
    h = h.replace("</style>", EXTRA_CSS + "</style>", 1)
    return h

def page_html(p):
    canon = "%s/questions/%s" % (BASE, p["slug"])
    out = [head(p["title"], p["meta"], canon), "</head>" if "</head>" not in HEAD else "", TOPAD]
    out = [x for x in out if x != ""]
    # HEAD already ends before </head>? ensure
    body = []
    body.append('<div class="breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/questions/">Sourced Q&amp;A</a> &rsaquo; %s</div>' % e(p["h1"]))
    body.append("<h1>%s</h1>" % e(p["h1"]))
    body.append('<p class="qa-intro">%s</p>' % e(p["intro"]))
    body.append('<p class="meta-line">Updated %s. Every answer below cites the sources it is built on.</p>' % p["date"])
    body.append('<div class="edu-note">General education only. This is not insurance, legal or tax advice. Policy wording, state law and carrier rules vary, so confirm anything that affects you with your agent, insurer or an attorney.</div>')
    body.append('<div class="toc"><strong>On this page</strong><ol>%s</ol></div>' % "".join('<li><a href="#q%d">%s</a></li>' % (i + 1, e(q)) for i, (q, _, _) in enumerate(p["qa"])))
    for i, (q, paras, keys) in enumerate(p["qa"], 1):
        body.append('<div class="qa-block" id="q%d"><h2>%s</h2>' % (i, e(q)))
        for para in paras:
            body.append("<p>%s</p>" % e(para))
        body.append('<p class="src">Sources: %s</p></div>' % "; ".join('<a href="%s" rel="noopener" target="_blank">%s</a>' % (e(S[k][1], quote=True), e(S[k][0])) for k in keys))
    body.append('<div class="gaps"><strong>What the sources do not cover</strong><ul>%s</ul></div>' % "".join("<li>%s</li>" % e(g) for g in p["gaps"]))
    body.append("<h2>Related Questions</h2><ul>%s</ul>" % "".join('<li><a href="/questions/%s">%s</a></li>' % (s, e(t)) for s, t in p["related"]))
    body.append('<p><a href="/questions/">All sourced questions</a> &middot; <a href="/qa/">General Q&amp;A</a></p>')
    jl = [
      {"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["meta"], "datePublished": p["date"], "dateModified": p["date"],
       "mainEntityOfPage": canon, "publisher": {"@type": "Organization", "name": "HorseInsurance.ai", "url": BASE}},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(paras)}} for q, paras, _ in p["qa"]]},
    ]
    scripts = "".join('<script type="application/ld+json">%s</script>\n' % json.dumps(j, ensure_ascii=False) for j in jl)
    return "\n".join(out).replace("</style>\n</head>", "</style>\n" + scripts + "</head>") + "\n" + "\n".join(body) + "\n" + BOTAD + "\n\n" + FOOT

def hub_html():
    canon = BASE + "/questions/"
    out = [head("Sourced Horse Insurance Questions | HorseInsurance.ai", "Sourced answers on horse insurance coverage, claims, euthanasia, liability, breeding and Arizona law, citing veterinary, university, government, court sources.", canon), TOPAD]
    body = ['<div class="breadcrumb"><a href="/">Home</a> &rsaquo; Sourced Q&amp;A</div>', "<h1>Sourced horse insurance questions</h1>",
            "<p class=\"qa-intro\">Each answer cites the veterinary, university, government or court source it comes from, and each page lists what the sources do not cover. The older <a href=\"/qa/\">general Q&amp;A</a> is unsourced.</p>",
            '<div class="edu-note">General education only. This is not insurance, legal or tax advice.</div>']
    for c in CLUSTER_ORDER:
        ps = [p for p in PAGES if p["cluster"] == c]
        if not ps: continue
        body.append('<div class="hub-cluster"><h2>%s</h2><ul>' % e(c))
        for p in ps:
            body.append('<li><a href="/questions/%s">%s</a> <span class="meta-line">(%d questions)</span></li>' % (p["slug"], e(p["h1"]), len(p["qa"])))
        body.append("</ul></div>")
    jl = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Sourced horse insurance questions", "url": canon}
    scripts = '<script type="application/ld+json">%s</script>\n' % json.dumps(jl)
    return "\n".join(out).replace("</style>\n</head>", "</style>\n" + scripts + "</head>") + "\n" + "\n".join(body) + "\n" + BOTAD + "\n\n" + FOOT

def gates():
    slugs = {p["slug"] for p in PAGES}
    errs = []
    for p in PAGES:
        if len(p["title"]) > 60: errs.append("title>60 %s %d" % (p["slug"], len(p["title"])))
        if not 120 <= len(p["meta"]) <= 160: errs.append("meta len %s %d" % (p["slug"], len(p["meta"])))
        if len(p["qa"]) < 4: errs.append("qa<4 " + p["slug"])
        for s, _ in p["related"]:
            if s not in slugs: errs.append("bad related %s -> %s" % (p["slug"], s))
        for q, paras, keys in p["qa"]:
            if not keys: errs.append("no source " + q)
            for k in keys:
                if k not in S: errs.append("bad key %s" % k)
            if re.search(r"\$\s?\d", " ".join(paras) + q): errs.append("price pattern: " + q)
    if len(slugs) != len(PAGES): errs.append("dup slugs")
    return errs

def main():
    errs = gates()
    if errs:
        print("\n".join(errs)); sys.exit(1)
    os.makedirs(os.path.join(ROOT, "questions"), exist_ok=True)
    for p in PAGES:
        open(os.path.join(ROOT, "questions", p["slug"] + ".html"), "w", encoding="utf-8").write(page_html(p))
    open(os.path.join(ROOT, "questions", "index.html"), "w", encoding="utf-8").write(hub_html())
    sm_path = os.path.join(ROOT, "sitemap.xml")
    sm = open(sm_path, encoding="utf-8").read()
    sm = re.sub(r"  <url><loc>https://horseinsurance\.ai/questions[^\n]*\n", "", sm)
    ents = ["  <url><loc>%s/questions/</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n" % (BASE, PAGES[0]["date"])]
    ents += ["  <url><loc>%s/questions/%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n" % (BASE, p["slug"], p["date"]) for p in PAGES]
    sm = sm.replace("</urlset>", "".join(ents) + "</urlset>")
    open(sm_path, "w", encoding="utf-8").write(sm)
    print("pages", len(PAGES), "qas", sum(len(p["qa"]) for p in PAGES))

if __name__ == "__main__":
    main()
