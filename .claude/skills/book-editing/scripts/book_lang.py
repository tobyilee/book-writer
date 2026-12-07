#!/usr/bin/env python3
"""Book-language rules shared by length_report.py and manuscript_lint.py.

The book language (`ko` default, `en`, `ja`) decides the reader-facing strings
of a manuscript — chapter headings, back-matter headings, leftover markers —
and the unit a chapter is measured in. The human-readable version of these
tables is profiles/_languages.md; keep the two in step.

Parsing is language-tolerant on purpose: chapter headings and markers of all
three languages are recognised whatever the book language is, so a manuscript
that slips into another language's convention is still split and still caught.
Only the unit and the report wording depend on the resolved language.
"""
import json
import os
import re

LANGS = ("ko", "en", "ja")
DEFAULT_LANG = "ko"

# `# 1장. 제목` / `# Chapter 1. Title` / `# 第1章 タイトル`
CHAPTER_HEAD = r"(?:(\d+)장|Chapter\s+(\d+)\b|第\s*(\d+)\s*章)"
H1_CHAPTER = re.compile(r"^# " + CHAPTER_HEAD)
PLAN_CHAPTER = re.compile(r"^#{2,4}\s*" + CHAPTER_HEAD)
PLAN_LANGUAGE = re.compile(r"^\s*[-*]\s*\**\s*(?:언어|language|言語)\s*:?\**\s*:?\s*`?([A-Za-z]{2})\b", re.I)

# Length unit. ko/ja count characters (spaces included, newlines not);
# en counts words. `scale` converts a Korean character target into the unit.
UNITS = {
    "ko": {"unit": "chars", "label": "글자", "suffix": "자", "scale": 1.0, "min_target": 500},
    "ja": {"unit": "chars", "label": "글자", "suffix": "자", "scale": 1.0, "min_target": 500},
    "en": {"unit": "words", "label": "단어", "suffix": "단어", "scale": 0.4, "min_target": 200},
}

# Leftover working markers. They must not reach the built book. A square-bracket
# marker may carry a description after a colon: `[이미지 예정: 완성 사진]`,
# `[image pending: plated dish]`, `[画像予定：盛り付け]`.
MARKERS = {
    "ko": ["(사실 확인 필요)", "[리서치 공백]", "[미완성]", "[이미지 예정]"],
    "en": ["(fact check needed)", "[research gap]", "[incomplete]", "[image pending]"],
    "ja": ["(要事実確認)", "[リサーチ不足]", "[未完成]", "[画像予定]"],
}

# Back matter that must be a `#` heading (a `##` is absorbed into the last chapter).
BACK_MATTER = {
    "ko": ["에필로그", "참고문헌", "부록", "작가의 말", "맺음말"],
    "en": ["Epilogue", "References", "Appendix", "Author's Note", "Afterword"],
    "ja": ["おわりに", "エピローグ", "参考文献", "付録", "あとがき", "むすび"],
}

# The number of a chapter or appendix heading itself (`# 3장.`, `# Chapter 3.`,
# `# 第3章`, `# Appendix A.`) is not a reference. The rest of the heading text and
# every other heading (`## 3장에서 배운 내용`) are still checked.
HEADING_NUMBER = re.compile(
    r"^(#\s+)(?:" + CHAPTER_HEAD + r"|(?:부록|Appendix|付録)\s*[A-Z])(?=[.:：\s]|$)")

# Chapter-number references (callbacks and previews) to cross-check.
CHAPTER_REFS = {
    "ko": r"[0-9]+장(에서|의 |에 |으로|을 |를 |과 |와 |부터|까지)|부록 [A-Z]",
    "en": r"\bChapters? [0-9]+|\bAppendix [A-Z]\b",
    "ja": r"第\s*[0-9０-９]+\s*章|付録\s*[A-Z]",
}

# Harness-internal role and file names that must not leak onto the page.
INTERNAL_NAMES = {
    "ko": r"리서처|fact-?checker|팩트체커|레퍼런스 문서|01_reference|research/|원장|오케스트레이터",
    "en": r"(?i)\bresearchers?\b|fact-?checker|reference document|01_reference|research/|\bledger\b|orchestrator",
    "ja": r"リサーチャー|fact-?checker|ファクトチェッカー|リファレンス文書|01_reference|research/|原簿|オーケストレーター",
}

# `<…>` in prose that the converter reads as an HTML tag (epubcheck then fails).
ANGLE_TAGS = {
    "ko": r"<[가-힣][^>]*>",
    "en": r"<(?!https?:|mailto:|ftp:)[A-Za-z][^<>@]*>",
    "ja": r"<[ぁ-ゖァ-ヺー一-鿿々][^>]*>",
}


def normalize(lang: str) -> str:
    """`en-US` -> `en`; anything outside the supported set -> the default."""
    primary = (lang or "").strip().lower().replace("_", "-").split("-")[0]
    return primary if primary in LANGS else DEFAULT_LANG


def chapter_number(match) -> int:
    return int(next(g for g in match.groups() if g))


def resolve_language(slug: str, argv=()) -> str:
    """--lang xx  >  book_manifest.json `language`  >  02_plan.md `- 언어:`  >  ko."""
    argv = list(argv)
    for i, a in enumerate(argv):
        if a.startswith("--lang="):
            return normalize(a.split("=", 1)[1])
        if a == "--lang" and i + 1 < len(argv):
            return normalize(argv[i + 1])
    manifest = os.path.join(slug, "book_manifest.json")
    if os.path.isfile(manifest):
        try:
            with open(manifest, encoding="utf-8") as f:
                value = json.load(f).get("language")
            if value:
                return normalize(value)
        except (OSError, ValueError):
            pass
    plan = os.path.join(slug, "02_plan.md")
    if os.path.isfile(plan):
        with open(plan, encoding="utf-8") as f:
            for ln in f:
                m = PLAN_LANGUAGE.match(ln)
                if m:
                    return normalize(m.group(1))
    return DEFAULT_LANG


def strip_lang_args(argv) -> list:
    """Positional arguments only: drops every --flag and the value after --lang."""
    out, skip = [], False
    for a in argv:
        if skip:
            skip = False
        elif a == "--lang":
            skip = True
        elif not a.startswith("--"):
            out.append(a)
    return out
