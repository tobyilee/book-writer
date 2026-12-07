#!/usr/bin/env python3
"""Add synthetic page numbers to a reflowable EPUB 3.

Reflowable EPUBs have no fixed pages, so readers (Thorium etc.) can only show
a progress percentage. This post-pass gives the book page numbers a reader can
display and jump to:

  - walks the spine in reading order and counts visible text characters
    (whitespace excluded);
  - every content document starts a new page, the way a printed chapter does;
  - after `chars_per_page` characters, the next block starts a new page.
    The default follows the book language (`dc:language` in the OPF):
    ko 700, ja 600, en 1500 — one printed page of prose in each;
  - each page start gets an empty `<span epub:type="pagebreak"
    role="doc-pagebreak" id="page-N" title="N" aria-label="N"/>`: as the first
    child of a paragraph / heading / list item, or just before a code block,
    table, list, figure or quote (those sit only where flow content is
    allowed), so the marker is always valid;
  - nav.xhtml gets a hidden `<nav epub:type="page-list">` listing every page;
  - the OPF declares `schema:accessibilityFeature pageNavigation`.
    `a11y:pageBreakSource` is left out: pandoc writes an EPUB 3.0 package
    whose prefixes do not include a11y, and EPUBCheck rejects it (OPF-027).

Usage: add_page_list.py <book.epub> [chars_per_page]
Rewrites the EPUB in place (mimetype stays first and stored) and prints
"pages: N" on success. Running it twice is a no-op (page-list already there).
"""
import html
import posixpath
import re
import sys
import zipfile

DEFAULT_CHARS_PER_PAGE = 700  # ~ one 신국판 page of Korean prose (~27 lines x ~32 chars incl. spaces)
# Visible characters (whitespace excluded) on one printed page, per book language.
# ja: a 四六判 page (~40 chars x ~16 lines, less paragraph breaks) holds about 600.
# en: a trade paperback page holds about 280 words, about 1,500 letters and marks.
CHARS_PER_PAGE = {"ko": DEFAULT_CHARS_PER_PAGE, "ja": 600, "en": 1500}
PAGE_LIST_TITLE = {"ko": "페이지", "ja": "ページ", "en": "Pages"}

TOKEN = re.compile(r"(<!--.*?-->|<!\[CDATA\[.*?\]\]>|<[^>]+>)|([^<]+)", re.S)
# Blocks whose first child may be a phrasing <span>: the marker goes just inside them.
BREAK_INSIDE = re.compile(r"<(p|h[1-6]|li)(\s[^>]*)?>$", re.I)
# Flow blocks (code, tables, lists, figures, quotes): the marker goes just before them.
# They only occur where flow content is allowed, so a <span> there is valid too.
BREAK_AHEAD = re.compile(r'<(pre|table|figure|blockquote|ul|ol|dl|div(?=\s[^>]*class="sourceCode"))(\s[^>]*)?>$', re.I)
SKIP_TEXT_IN = {"style", "script", "title"}


def visible_len(text):
    return len(re.sub(r"\s+", "", html.unescape(text)))


def marker(page):
    return (
        f'<span epub:type="pagebreak" role="doc-pagebreak" id="page-{page}"'
        f' title="{page}" aria-label="{page}"></span>'
    )


def paginate(xhtml, start_page, chars_per_page):
    """Return (new_xhtml, [page numbers started in this document])."""
    out, pages = [], []
    page = start_page
    in_body = False
    skip = None
    count = 0
    need_break = True  # each content document opens a new page
    for m in TOKEN.finditer(xhtml):
        tag, text = m.group(1), m.group(2)
        if tag is not None:
            if in_body and need_break and BREAK_AHEAD.match(tag):
                page += 1
                pages.append(page)
                out.append(marker(page))
                need_break = False
                count = 0
            out.append(tag)
            low = tag.lower()
            if low.startswith("<body"):
                in_body = True
            elif low.startswith("</body"):
                in_body = False
            name = re.match(r"</?([a-zA-Z0-9]+)", tag)
            if name and name.group(1).lower() in SKIP_TEXT_IN:
                skip = None if tag.startswith("</") else name.group(1).lower()
            if in_body and need_break and BREAK_INSIDE.match(tag) and not tag.endswith("/>"):
                page += 1
                pages.append(page)
                out.append(marker(page))
                need_break = False
                count = 0
        else:
            out.append(text)
            if in_body and skip is None:
                count += visible_len(text)
                if count >= chars_per_page:
                    need_break = True
    return "".join(out), pages


def main():
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    path = sys.argv[1]

    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        data = {i.filename: z.read(i.filename) for i in infos}

    container = data["META-INF/container.xml"].decode("utf-8")
    opf_path = re.search(r'full-path="([^"]+)"', container).group(1)
    opf_dir = posixpath.dirname(opf_path)
    opf = data[opf_path].decode("utf-8")

    # Book language: the primary subtag of dc:language (`en-US` -> `en`).
    lang_m = re.search(r"<dc:language[^>]*>\s*([A-Za-z]+)", opf)
    lang = lang_m.group(1).lower() if lang_m else "ko"
    if len(sys.argv) > 2 and sys.argv[2]:
        chars_per_page = int(sys.argv[2])
    else:
        chars_per_page = CHARS_PER_PAGE.get(lang, DEFAULT_CHARS_PER_PAGE)

    items = {}
    for m in re.finditer(r"<item\s[^>]*>", opf):
        t = m.group(0)
        iid = re.search(r'\bid="([^"]+)"', t).group(1)
        href = re.search(r'\bhref="([^"]+)"', t).group(1)
        props = re.search(r'\bproperties="([^"]+)"', t)
        items[iid] = (posixpath.normpath(posixpath.join(opf_dir, href)), props.group(1).split() if props else [])
    nav_path = next(p for p, props in items.values() if "nav" in props)
    nav = data[nav_path].decode("utf-8")
    if 'epub:type="page-list"' in nav:
        print("pages: already present")
        return 0

    spine = re.findall(r'<itemref\s[^>]*idref="([^"]+)"', opf)
    page = 0
    entries = []  # (page, doc path)
    for idref in spine:
        doc_path, _ = items[idref]
        if doc_path == nav_path or not doc_path.endswith((".xhtml", ".html")):
            continue
        xhtml = data[doc_path].decode("utf-8")
        if re.search(r'id="page-\d+"', xhtml):
            raise SystemExit(f"{doc_path}: id page-N already used — refusing to add colliding ids")
        new, pages = paginate(xhtml, page, chars_per_page)
        if pages:  # documents with no paragraph/heading (the cover image) get no page
            data[doc_path] = new.encode("utf-8")
            entries += [(p, doc_path) for p in pages]
            page = pages[-1]

    nav_dir = posixpath.dirname(nav_path)
    lis = "".join(
        f'<li><a href="{posixpath.relpath(doc, nav_dir) if nav_dir else doc}#page-{p}">{p}</a></li>'
        for p, doc in entries
    )
    page_nav = (
        '<nav epub:type="page-list" role="doc-pagelist" id="page-list" hidden="hidden">'
        f"<h1>{PAGE_LIST_TITLE.get(lang, PAGE_LIST_TITLE['ko'])}</h1><ol>{lis}</ol></nav>\n"
    )
    data[nav_path] = nav.replace("</body>", page_nav + "</body>", 1).encode("utf-8")

    if "pageNavigation" not in opf:
        meta = '<meta property="schema:accessibilityFeature">pageNavigation</meta>\n  '
        data[opf_path] = opf.replace("</metadata>", meta + "</metadata>", 1).encode("utf-8")

    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w") as z:
        for i in infos:
            comp = zipfile.ZIP_STORED if i.filename == "mimetype" else zipfile.ZIP_DEFLATED
            z.writestr(zipfile.ZipInfo(i.filename, date_time=i.date_time), data[i.filename], compress_type=comp)
    import os
    os.replace(tmp, path)
    print(f"pages: {len(entries)} ({chars_per_page} chars/page)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
