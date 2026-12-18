#!/usr/bin/env python3
"""The grouse Handbook: the per-category guides in docs/guides/ become one book at web/book/index.html.

The guides are the single source — the book is generated from them, so the two can never drift. Each
guide's cross-links (`sql-injection.md`) become in-page anchors; links to repo docs point at GitHub.

    python3 tools/gen-book.py            # write web/book/index.html
    python3 tools/gen-book.py --check    # fail if it is stale (for CI/tests)

No headless Chrome, no generated art: the openers are clean numbered plates, so this runs anywhere and
never wakes the GPU. See docs/RULES.md — the book only ever points you at 127.0.0.1 and the crackmes.
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
OUT = "web/book/index.html"
REPO = "https://github.com/nulljosh/grouse/blob/main"

# The reading order and the clean chapter titles. The guide files keep their own longer H1s.
ORDER = [
    ("sql-injection", "SQL injection"),
    ("xss", "Cross-site scripting"),
    ("access-control", "Broken access control"),
    ("broken-auth", "Broken authentication"),
]

PREFACE = """\
This is a field guide to five ways an application trusts input it should not, each one practised against
a target on your own Mac — never anyone else's. The dojo is [grouse](../): OWASP Juice Shop pinned to
`127.0.0.1`, and a handful of small binaries to crack. Every page here points only there.

One sentence runs under all of it: **the app trusts input it shouldn't.** SQL injection trusts your input
as query. Cross-site scripting trusts it as page markup. Broken access control trusts the id you ask for.
Broken authentication trusts a weak secret. Learn to see that one sentence and the hundred and eighty-odd
Juice Shop challenges collapse into five ideas.

Do each challenge yourself in the browser first, then read the chapter for *why* it worked and how to fix
it. The honest judge is Juice Shop's own score board: a payload that returns `200` without exploiting
anything never counts. Before anything else, read the rules of engagement — they bind you and they are the
whole point.

> Everything in here is allowed inside the room, and nothing in here is allowed outside it. The target is
`127.0.0.1` or a listed training platform, never a site, account or network you do not own. Unauthorized
access is a crime even when nothing breaks. [Read the full rules](RULES).
"""


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def relink(text):
    """Guide cross-links to in-page anchors; repo-doc links to GitHub."""
    for cid, _ in ORDER:
        text = re.sub(r"\((?:\.\./)?" + re.escape(cid) + r"\.md\)", "(#" + cid + ")", text)
    text = text.replace("(../RULES.md)", "(#rules)").replace("(RULES)", "(#rules)")
    text = re.sub(r"\(\.\./([A-Za-z0-9_-]+)\.md\)", r"(" + REPO + r"/docs/\1.md)", text)
    return text


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", lambda m: "<code>" + m.group(1) + "</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)",
               lambda m: f'<a href="{m.group(2)}"{"" if m.group(2).startswith("#") else " target=_blank rel=noopener"}>{m.group(1)}</a>',
               s)
    return s


def render(text, cid):
    """One chapter body (its H1 already stripped) to HTML."""
    lines, out, i, para = text.split("\n"), [], 0, []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            lang = line[3:].strip()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            body = html.escape("\n".join(lines[i + 1:j]), quote=False)
            tag = f'<span class="lang">{lang or "shell"}</span>' if lang != "output" else ""
            cls = "code out" if lang == "output" else "code"
            out.append(f'<div class="{cls}">{tag}<pre><code>{body}</code></pre></div>')
            i = j + 1
            continue
        m = re.match(r"^(#{1,4}) (.*)", line)
        if m:
            flush()
            lvl, words = len(m.group(1)), m.group(2)
            out.append(f'<h{lvl} id="{cid}-{slug(words)}">{inline(words)}</h{lvl}>')
        elif line.strip() in ("---", "***"):
            flush()
            out.append('<hr class="rule">')
        elif line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].removeprefix(" "))
                i += 1
            head = re.match(r"^\*\*([^*]+)\*\*\s*", quote[0])
            kind = head.group(1) if head else "Note"
            if head:
                quote[0] = quote[0][head.end():]
            inner = render("\n".join(quote), cid)
            out.append(f'<aside class="box {slug(kind)}"><p class="box-h">{inline(kind)}</p>{inner}</aside>')
            continue
        elif re.match(r"^(- |\d+\. )", line):
            flush()
            ordered = not line.startswith("- ")
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join("<li>" + inline(x) + "</li>" for x in items) + f"</{tag}>")
            continue
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def chapter(cid, title, number, text):
    body = render(relink(text), cid)
    big = str(number) if number else "&middot;"
    no = f'<p class="chap-no"><span>{"Chapter " + str(number) if number else "Preface"}</span><b>{big}</b></p>'
    src = f'<a class="edit" href="{REPO}/docs/guides/{cid}.md" target=_blank rel=noopener>Edit this chapter</a>' if number else ""
    return (f'<section class="chapter" id="{cid}">'
            f'<header class="opener">{no}<h1 id="{cid}-top">{inline(title)}</h1></header>'
            f'{body}{src}</section>')


def chapters_and_toc():
    parts, toc = [], []
    # preface
    parts.append(chapter("preface", "The one sentence", None, PREFACE))
    toc.append(f'<li><a href="#preface"><small>&middot;</small>The one sentence</a></li>')
    # the guides
    for n, (cid, title) in enumerate(ORDER, 1):
        path = f"docs/guides/{cid}.md"
        text = open(path).read()
        text = re.sub(r"^# .*\n", "", text, count=1)      # drop the guide's own H1; the opener shows the title
        parts.append(chapter(cid, title, n, text))
        toc.append(f'<li><a href="#{cid}"><small>{n}</small>{inline(title)}</a></li>')
    # a short rules appendix, inlined so the book is self-contained offline
    rules = open("docs/RULES.md").read()
    rules = re.sub(r"^# .*\n", "", rules, count=1)
    parts.append(f'<section class="chapter appendix" id="rules">'
                 f'<header class="opener"><p class="chap-no"><span>Appendix</span><b>&sect;</b></p>'
                 f'<h1 id="rules-top">Rules of engagement</h1></header>{render(relink(rules), "rules")}</section>')
    toc.append(f'<li><a href="#rules"><small>&sect;</small>Rules of engagement</a></li>')
    return "\n".join(parts), "\n".join(toc)


def page():
    version = re.search(r"version-(v[\d.]+)", open("README.md").read()).group(1)
    body, toc = chapters_and_toc()
    tpl = open("web/book/page.html").read()
    return tpl.replace("{{toc}}", toc).replace("{{chapters}}", body).replace("{{version}}", version)


if __name__ == "__main__":
    out = page()
    if "--check" in sys.argv:
        stale = not os.path.exists(OUT) or open(OUT).read() != out
        print("stale, run python3 tools/gen-book.py" if stale else "book up to date")
        sys.exit(1 if stale else 0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(out)
    print(f"wrote {OUT}, {len(ORDER)} chapters + preface + rules")
