# 책 언어 레지스트리

책의 언어는 장르와 별개의 축이다. 장르 프로필(`profiles/{genre}/`)이 "어떤 목소리와 구조로 쓰는가"를 정한다면, 책 언어는 "독자가 읽는 글자가 어느 언어인가"를 정한다. 오케스트레이터가 Phase 0에서 `language`를 확정하면, 독자에게 보이는 글을 쓰는 모든 에이전트(planner·chapter-writer·editor·fact-checker·continuity-keeper·manuscript-reviewer·style-guardian·epub-builder·cover-designer)가 이 문서의 규약을 따른다.

| language | 언어 | 비고 |
|----------|------|------|
| `ko` | 한국어 | **기본값.** 입력이 없으면 지금까지의 동작 그대로다 |
| `en` | 영어 | |
| `ja` | 일본어 | |

사용자는 프롬프트에 `언어: en`처럼 한 줄을 넣거나(`장르:`·`저자:`와 같은 방식. `Language:`·`言語:`도 같다), 요청 문장에 "영어로 써줘"·"write the book in Japanese"처럼 분명히 적는다. 둘 다 없으면 `ko`다 — 프롬프트를 쓴 언어만으로는 바뀌지 않는다. 값은 `book_manifest.json`의 `language`에 기록되고, 재실행은 그 값을 그대로 쓴다. 지역 태그(`en-US` 등)를 주면 EPUB에는 그대로 실리고, 아래 규약은 앞 두 글자로 고른다.

## 무엇이 책 언어를 따르는가

**독자가 읽는 것은 모두 책 언어로 쓴다** — 책 제목·부제, 장 본문, 장·절 제목, 서문·에필로그·부록·참고문헌 헤딩, 콜로폰, 그림 캡션, 표·구조화 블록의 라벨, 표지의 글자, 매니페스트의 `title`·`subtitle`·`description`·`cover_alt`, 그리고 EPUB 옆에 나가는 책 소개 markdown.

**하네스 안에서만 도는 것은 한국어 그대로 둔다** — 에이전트 지침·스킬, `02_plan.md`의 틀(섹션 제목과 `예상 분량`·`확정 제목` 같은 필드 이름), 로그(`factcheck_log.md`·`continuity_log.md`·`style_log.md`)와 판정 라벨(`미해소` 등), `editor_notes.md`·`integration_notes.md`·`length_report.md`·`05_acceptance.md`, HTML 주석(`<!-- 새 정전: ... -->`·`<!-- 개정: ... -->`), 완료 보고. 스크립트와 다른 에이전트가 이 이름들을 키로 읽기 때문이다. 계획 안에서도 독자에게 그대로 나가는 값(제목 후보, 장 제목, 용어 표기)은 책 언어로 적는다.

리서치는 책 언어의 자료 비중을 높인다(영어 책이면 영어 자료, 일본어 책이면 일본어 자료와 일본 커뮤니티). 직접 인용은 원문 언어 그대로 두고, 필요하면 책 언어로 옮긴 뜻을 곁들인다.

## 지면 규약

| 항목 | `ko` | `en` | `ja` |
|------|------|------|------|
| 장 헤딩 | `# 1장. 제목` | `# Chapter 1. Title` | `# 第1章 タイトル` |
| 장 가리키기 | `3장에서` | `in Chapter 3` | `第3章で` |
| 저자 | `## 저자` | `## Author` | `## 著者` |
| 콜로폰 | `## 판권` | `## Copyright` | `## 奥付` |
| 서문 | `## 서문` | `## Preface` | `## はじめに` |
| 목차 | `## 목차` | `## Contents` | `## 目次` |
| 에필로그 | `# 에필로그` | `# Epilogue` | `# おわりに` |
| 부록 | `# 부록 A. 제목` | `# Appendix A. Title` | `# 付録A タイトル` |
| 참고문헌 | `# 참고문헌` | `# References` | `# 参考文献` |
| 작가의 말 (narrative) | `# 작가의 말` | `# Author's Note` | `# あとがき` |
| 머리말 (essay) | `## 머리말` | `## Foreword` | `## まえがき` |
| 이 책 활용법 (practical) | `## 이 책 활용법` | `## How to Use This Book` | `## 本書の使い方` |
| 준비물 총정리 (practical) | `# 준비물 총정리` | `# Equipment and Supplies` | `# 準備するもの` |
| 그림 캡션 | `그림 1. 설명` | `Figure 1. Caption` | `図1. 説明` |
| 표지 대체 텍스트 기본값 | `{제목} 표지` | `Cover of {title}` | `{タイトル} 表紙` |

장 번호는 세 언어 모두 아라비아 숫자로 쓴다(`第一章`이 아니라 `第1章`). 스크립트가 장을 번호로 나누기 때문이다. 장 뒤에 오는 부속(에필로그·부록·참고문헌·작가의 말)을 `#`로 쓰는 규칙은 언어와 무관하다.

**콜로폰 라벨.** 값(판본 번호·날짜·식별자·라이선스 코드)은 매니페스트 그대로이고 라벨만 바뀐다. 라이선스 코드 문자열(`CC BY-NC-SA 4.0`)은 어느 언어에서도 옮기지 않는다 — epub-builder가 이 문자열로 대조한다.

| `ko` | `en` | `ja` |
|------|------|------|
| `**판본:**` | `**Edition:**` | `**版:**` |
| `**발행일:**` | `**Published:**` | `**発行日:**` |
| `**저자:**` | `**Author:**` | `**著者:**` |
| `**식별자:**` | `**Identifier:**` | `**識別子:**` |
| `### 라이선스` | `### License` | `### ライセンス` |
| `### 출처` | `### Credits` | `### 制作` |

라이선스 문장과 Creative Commons 링크는 책 언어의 것을 쓴다: `en` — "This book is released under the **CC BY-NC-SA 4.0** license — [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-nc-sa/4.0/)." / `ja` — 「本書は **CC BY-NC-SA 4.0** ライセンスで公開する — [クリエイティブ・コモンズ 表示 - 非営利 - 継承 4.0 国際](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ja)。」 출처 줄: `en` — "This book was generated with the [book-writer](https://github.com/tobyilee/book-writer) harness v{harness_version}." / `ja` — 「本書は [book-writer](https://github.com/tobyilee/book-writer) ハーネス v{harness_version} で自動生成した。」

## 작업 마커

저술 중에 남기고 출간 전에 반드시 닫는 표시다. 책 언어의 형태로 쓴다. 수락 게이트의 검사(`manuscript_lint.py`)는 책 언어와 상관없이 세 언어의 형태를 모두 찾으므로, 다른 언어의 형태가 섞여 들어가도 잡힌다. 대괄호 마커는 콜론 뒤에 설명을 붙일 수 있다 — `[이미지 예정: 완성 사진]`, `[image pending: plated dish]`, `[画像予定: 盛り付け]`. 네 마커 모두 원고에 남아 있으면 빌드 중단 사유다.

| 뜻 | `ko` | `en` | `ja` |
|----|------|------|------|
| 근거가 없어 확인이 필요한 사실 | `(사실 확인 필요)` | `(fact check needed)` | `(要事実確認)` |
| 리서치가 비어 쓰지 못한 곳 | `[리서치 공백]` | `[research gap]` | `[リサーチ不足]` |
| 빠진 장의 자리 | `[미완성]` | `[incomplete]` | `[未完成]` |
| 아직 없는 이미지의 자리 (practical) | `[이미지 예정]` | `[image pending]` | `[画像予定]` |

## 분량 단위

한국어와 일본어는 글자 수로, 영어는 단어 수로 잰다. 영어는 단어 길이가 들쭉날쭉해 글자 수가 분량 감각과 맞지 않기 때문이다.

| | `ko` | `en` | `ja` |
|---|------|------|------|
| 단위 | 글자 (공백 포함) | 단어 | 글자 (공백 포함) |
| 한국어 기준값에서 환산 | ×1 | ×0.4 | ×1 |
| 예: tech-book 장 기본값 3,000~6,000자 | 3,000~6,000자 | 1,200~2,400 words | 3,000~6,000자 |
| 쪽 번호 기본값 `chars_per_page` (공백 뺀 글자) | 700 | 1500 | 600 |

- 프로필 `scaffolds.md`의 분량 가이드(챕터당 글자 수, 소절 상한 등)는 한국어 기준이다. `en` 책은 0.4를 곱해 단어 수로 읽는다(한국어 2.5자가 영어 한 단어 남짓). `ja` 책은 숫자를 그대로 쓴다.
- planner는 `02_plan.md`의 분량을 책 언어의 단위로 적는다 — `en`이면 `- **예상 분량:** 2,000 words`. ±15% 목표와 `length_report.py`의 판정(중앙값 70%·150%, 계획 ±20%)은 단위만 바뀌고 그대로다.
- `length_report.py`는 언어를 `--lang` → `book_manifest.json`의 `language` → `02_plan.md`의 `- 언어:` 줄 → `ko` 순으로 정한다. 저술 중에는 매니페스트가 아직 없으므로, planner가 계획의 "책 특성"에 `- 언어: {language}`를 적어야 저술가의 실측이 맞는 단위로 나온다.
- `chars_per_page`는 리더에 보이는 쪽 번호의 간격이다. 세 언어 모두 공백을 뺀 글자 수로 세며, 기본값은 인쇄본 한 쪽 분량이다(한국어 신국판 약 700자, 일본어 四六判 약 600자, 영어 페이퍼백 약 280단어 ≈ 1,500자). 매니페스트의 `chars_per_page`로 책마다 바꿀 수 있다.

## EPUB

`build_epub.sh`가 매니페스트 `language`를 `dc:language`와 각 문서의 `<html lang>`으로 넣는다. `epub.css`는 `:lang(en)`·`:lang(ja)`로 그 언어의 글꼴 스택을 고른다(`ko`는 기본 스택). 일본어를 한국어 글꼴로 그리면 한자가 한국식 자형으로 나오므로 스택을 나눴다. mermaid 그림 캡션은 `그림 N.`·`Figure N.`·`図N.`을 모두 인식하고, 표지 대체 텍스트 기본값과 쪽 목록의 제목도 언어를 따른다.

## 재사용 partial

practical 요리 계열의 환산표·영양표 partial은 언어별 파일이다 — `profiles/practical/partials/conversion-tables.md`(`ko`), `conversion-tables.en.md`, `conversion-tables.ja.md`. 값은 세 파일이 같고 표 제목·라벨·비고만 그 언어다. editor는 책 언어의 파일을 복사한다.

## 장르 프로필과의 관계 (임시)

지금의 프로필은 한국어 문체 규칙이다. `en`·`ja` 전용 voice 프로필이 생기기 전까지는 `profiles/_registry.md`의 "다른 언어로 쓸 때 (임시 규칙)"을 따른다.

## 새 언어 추가하기

1. 이 문서의 표마다 열을 추가한다
2. `.claude/skills/book-editing/scripts/book_lang.py`의 표(장 헤딩·단위·마커·부속 헤딩·참조·내부 이름·꺾쇠)에 같은 언어를 추가한다
3. `add_page_list.py`의 `CHARS_PER_PAGE`·`PAGE_LIST_TITLE`, `build_epub.sh`의 표지 대체 텍스트·캡션 패턴, `epub.css`의 `:lang()` 글꼴 스택을 추가한다
4. `CLAUDE.md` 변경 이력에 기록한다
