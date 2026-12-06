#!/usr/bin/env python3
"""Language-aware greps over the integrated manuscript.

Usage: python3 manuscript_lint.py {slug} [--only a,b,...] [--lang ko|en|ja]
       python3 manuscript_lint.py path/to/file.md [...]

One place for the pattern checks the editor (build safety) and the acceptance
gate run, so they work for ko, en and ja books alike. The language comes from
--lang > book_manifest.json `language` > the plan's `- 언어:` line > ko.

Checks (names for --only):
  markers     leftover working markers — (사실 확인 필요) · [리서치 공백] · [미완성]
              · [이미지 예정] and their en/ja forms, bare or with a description
              (`[이미지 예정: 완성 사진]`). All three languages are always searched.
  chapters    chapter headings found (`# N장` / `# Chapter N` / `# 第N章`)
  sections    chapters with no `##` section (the EPUB TOC shows none for them)
  backmatter  epilogue / appendix / references headings; `##` ones are flagged
  refs        chapter-number callbacks and previews, to cross-check by reading
              (heading text included; only a heading's own number is skipped)
  angle       `<…>` in prose that the converter reads as an HTML tag
  internal    harness role / file names on the page

Output is `line:text` like grep -n. A match is a candidate, not a verdict:
read the line before judging. Exit code 1 when leftover markers exist.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book_lang import (ANGLE_TAGS, BACK_MATTER, CHAPTER_REFS, H1_CHAPTER,  # noqa: E402
                       HEADING_NUMBER, INTERNAL_NAMES, MARKERS, resolve_language,
                       strip_lang_args)
from length_report import outside_fences  # noqa: E402

CHECKS = ("markers", "chapters", "sections", "backmatter", "refs", "angle", "internal")
INLINE_CODE = re.compile(r"(`+).*?\1")


def marker_pattern() -> re.Pattern:
    parts = []
    for forms in MARKERS.values():
        for form in forms:
            body = re.escape(form[1:-1]).replace(r"\ ", r"\s*")
            if form[0] == "(":
                parts.append(r"[(（]\s*" + body + r"\s*[)）]")
            else:  # optional description: `[marker: ...]`
                parts.append(r"[\[［]\s*" + body + r"\s*(?:[:：][^\]］\n]*)?[\]］]")
    return re.compile("|".join(parts), re.I)


def main() -> int:
    args = strip_lang_args(sys.argv[1:])
    if not args:
        sys.exit(__doc__)
    target = args[0]
    path = target if os.path.isfile(target) else os.path.join(target, "04_manuscript.md")
    slug = os.path.dirname(path) or "."
    lang = resolve_language(slug, sys.argv[1:])
    only = CHECKS
    for i, a in enumerate(sys.argv[1:], 1):
        if a.startswith("--only="):
            only = tuple(a.split("=", 1)[1].split(","))
        elif a == "--only" and i + 1 < len(sys.argv):
            only = tuple(sys.argv[i + 1].split(","))
    with open(path, encoding="utf-8") as f:
        text = f.read()
    lines = list(outside_fences(text))  # [(line, in_fence)]
    numbered = list(enumerate(lines, 1))
    found_markers = 0

    def section(name, title, hits, empty="0건"):
        if name not in only:
            return
        print(f"## {name} — {title}")
        for hit in hits:
            print(hit)
        if not hits:
            print(f"({empty})")
        print()

    print(f"# manuscript lint: {path} (언어 {lang})\n")

    pat = marker_pattern()
    hits = [f"{n}:{ln}" for n, (ln, _) in numbered if pat.search(ln)]
    found_markers = len(hits)
    section("markers", "미해소 마커 (한 건이라도 있으면 빌드 중단 사유)", hits)

    chapters, sectionless, backmatter = [], [], []
    current, has_section = None, False
    back = "|".join(re.escape(b) for forms in BACK_MATTER.values() for b in forms)
    back_pat = re.compile(rf"^(#{{1,2}}) ({back})")
    for n, (ln, in_fence) in numbered:
        if in_fence:
            continue
        if ln.startswith("# "):
            if current and not has_section:
                sectionless.append(current)
            current = f"{n}:{ln}" if H1_CHAPTER.match(ln) else None
            has_section = False
            if current:
                chapters.append(current)
        elif ln.startswith("## "):
            has_section = True
        m = back_pat.match(ln)
        if m:
            flag = "  ⚠️ `##` — `#`로 올린다" if m.group(1) == "##" else ""
            backmatter.append(f"{n}:{ln}{flag}")
    if current and not has_section:
        sectionless.append(current)
    section("chapters", f"장 헤딩 {len(chapters)}개", chapters)
    section("sections", "절(`##`)이 없는 장", sectionless)
    section("backmatter", "장 뒤 부속 헤딩 (`#`여야 한다)", backmatter)

    ref_pat = re.compile(CHAPTER_REFS[lang])
    hits = [f"{n}:{ln}" for n, (ln, in_fence) in numbered
            if not in_fence and ref_pat.search(HEADING_NUMBER.sub(r"\1", ln))]
    section("refs", "장 번호 참조 (가리키는 장에 그 내용이 있는지 읽어서 확인)", hits)

    angle_pat = re.compile(ANGLE_TAGS[lang])
    hits = []
    for n, (ln, in_fence) in numbered:
        if in_fence:
            continue
        prose = INLINE_CODE.sub("", re.sub(r"\\[<>]", "", ln))
        if angle_pat.search(prose):
            hits.append(f"{n}:{ln}")
    section("angle", "산문 속 꺾쇠 — `\\<…\\>`나 코드 스팬으로 바꾼다", hits)

    name_pat = re.compile(INTERNAL_NAMES[lang])
    hits = [f"{n}:{ln}" for n, (ln, _) in numbered if name_pat.search(ln)]
    section("internal", "하네스 내부 역할·파일 이름 (주제상 정당한 쓰임은 둔다)", hits)

    return 1 if found_markers and "markers" in only else 0


if __name__ == "__main__":
    sys.exit(main())
