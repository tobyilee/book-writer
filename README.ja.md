# Book Writer — AI による書籍執筆の自動化ハーネス

[한국어](README.md) · [English](README.en.md) · **日本語**

[![Version](https://img.shields.io/badge/harness-v2.3.0-blue.svg)](VERSION) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Books: CC BY-NC-SA 4.0](https://img.shields.io/badge/books-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

テーマ、主な内容、対象読者を渡すだけで、リサーチから EPUB のビルドまでを一度に実行する**エージェントハーネス**である。v1.3.0 から**ジャンル別の文体プロファイル**に対応している — 技術書(Toby の文体)・小説・実用書(料理/旅行)・エッセイ。ジャンルは自動で判定してから確認し、既定値は `tech-book` である(下の[ジャンルプロファイル](#ジャンルプロファイル)を参照)。著者名は既定値の `Toby-AI` から好きな値に変えられる(下の[著者名の変更](#著者名の変更)を参照)。v2.3.0 から本を**韓国語(既定)・英語・日本語**で書ける(下の[本の言語](#本の言語)を参照)。

- **Repo:** https://github.com/tobyilee/book-writer
- **ハーネスのバージョン:** `v2.3.0`(単一の出所: プロジェクトルートの [`VERSION`](VERSION)。変更履歴は [CLAUDE.md](CLAUDE.md#변경-이력) を参照)
- **ライセンス:** ハーネスのコードは **MIT**([`LICENSE`](LICENSE))。生成される本の内容の既定値は **CC BY-NC-SA 4.0** — `book_manifest.json` の `license` フィールドで本ごとに変更できる
- **実行環境:** [Claude Code](https://claude.com/claude-code) + Claude Agent SDK
- **執筆モデル:** すべてのエージェントが現在のセッションのモデル設定をそのまま引き継ぐ(エージェントごとの `model` 固定はない)

> **二つのバージョンを混同しないこと。** 上の*ハーネスのバージョン*([`VERSION`](VERSION) が単一の出所。このツール自体)と、出力ファイル名 `{本のタイトル}-v{version}.epub` に入る `version`(*本のマニフェストの版*。それぞれの本の版)は別々に進む。本の奥付には両方のバージョンが載る。

> **言語についての注意。** ハーネス自体 — エージェントの指示、スキル、計画のひな形、検査ログ、完了報告 — は韓国語で書かれている。本の言語に従うのは*本*である。プロンプトはどの言語で書いてもよい。

## このハーネスがすること

テーマを渡すと、次のことを自動で行う。

1. **リサーチ** — ウェブ・論文・コミュニティを並列に調べ、リファレンス文書を作る
2. **執筆計画** — タイトル候補、本の特性、章の一覧と物語の流れを設計する
3. **計画の承認** — 設計の根拠と一緒に計画を見せ、ユーザーの承認を受ける(希望すればレビュアーエージェントが 1 回だけ批判的に検討する)
4. **章の執筆** — 最大 4 人の執筆者が連続した章のまとまりを並列に書く。まとまりが終わるたびに 1 回の検査がその場で訂正する。tech-book はファクトチェッカー(具体的な主張の全体)、practical はファクトチェッカー(安全・健康・法規の事実)、narrative は連続性キーパーが担当する
5. **編集** — 章を統合し、つなぎ・用語・全巻の変化を整え、はじめに・おわりに・参考文献を書く
6. **受け入れゲート** — 新しいコンテキストのレビュアーが本全体を 1 回判定する(未解決のマーカーや事実の誤りが残っていればビルドしない)
7. **表紙 + EPUB ビルド + 本の紹介** — 表紙画像を生成し、pandoc で EPUB 3 を組み立て、対になる本の紹介 markdown を書く

成果物は、プロジェクトルートに二つのファイルが対で保存される。

- `{本のタイトル}-v{version}.epub` — 本文の EPUB
- `{本のタイトル}-v{version}.md` — 外部の読者に向けた本の紹介(ログライン、対象読者、主な約束、目次、著者紹介、本の情報)。ブログ・ストア・SNS にそのまま貼れるように書かれる。

## 事前準備

### 必須

| ツール | 用途 | インストール |
|--------|------|--------------|
| [Claude Code](https://claude.com/claude-code) | ハーネスの実行環境 | 公式のインストールガイドを参照 |
| `pandoc` ≥ 3.0 | EPUB の生成 | `brew install pandoc` |
| `python3` ≥ 3.8 | ビルドスクリプトのメタデータ解析 | macOS に標準で入っている |

### 任意(あるとよい)

| ツール | 用途 | インストール |
|--------|------|--------------|
| `epubcheck` | EPUB の標準検証 | `brew install epubcheck` |
| `imagemagick` | 表紙画像のフォールバック生成 | `brew install imagemagick` |
| 画像生成 MCP/API | 表紙画像の実際の生成 | 利用環境による |

## インストール

```bash
git clone https://github.com/tobyilee/book-writer.git
cd book-writer
# 必要なツールがなければ、上の「事前準備」からインストールする
```

このディレクトリで Claude Code を実行すると、`.claude/agents/`、`.claude/skills/`、`CLAUDE.md` が自動で読み込まれる。

## クイックスタート

Claude Code のプロンプトに、テーマ・内容・対象読者を自然な文章で入力すると、`book-writing-orchestrator` スキルが自動で起動する。

```
テーマ: 効果的な SQL クエリチューニング
主な内容: 実行計画の読み方、インデックス設計、N+1 の回避、実践事例
対象読者: バックエンドのジュニア開発者(SQL の基本は分かるレベル)
分量: 150 ページほど
언어: ja
このテーマで本を書いて。
```

本の言語を決める方法は二つある。設定行 `언어: ja`(`言語: ja` や `Language: ja` と書いてもよい)を入れるか、「日本語で本を書いて」のように依頼の文章ではっきり指定する。どちらもなければ本は韓国語で書かれる — プロンプトを日本語で書いただけでは本の言語は変わらない。ほかの設定行(`장르:`・`저자:`・`라이선스:`・`모드:`)のキーは韓国語で、プロンプトの残りはどの言語でもよい。

オーケストレーターが Phase 0 から Phase 5 まで順に進め、各 Phase で必要なエージェントを自動で呼び出す。途中で計画ができると、ユーザーの承認を求める地点がある。

### 期待される成果物

```
{slug}/
├── research/                # Phase 1 の元資料(保存される — 再実行でも残る)
│   ├── web.md
│   ├── papers.md
│   └── community.md
├── 01_reference.md          # リサーチのまとめ
├── 02_plan.md               # 執筆計画(承認された最終版)
├── 03_review_log.md         # 計画レビューの記録(plan-reviewer を頼んだときだけ)
├── chapters/
│   ├── 01_draft.md / 01_final.md
│   ├── 02_draft.md / 02_final.md
│   └── ...
├── 04_manuscript.md         # 統合原稿
├── 05_acceptance.md         # 全巻の受け入れ判定(Phase 4.5、manuscript-reviewer)
├── style_log.md             # 文体検査のログ(style-guardian を頼んだときだけ)
├── factcheck_log.md         # 事実検証のログ(tech-book・practical、追記専用の単一ファイル)
├── story_bible.md           # 人物・関係・世界観・時系列・伏線の台帳(narrative のみ)
├── continuity_log.md        # 連続性検査のログ + 章ごとのペーシング計測(narrative のみ)
├── pacing_report.md         # 感情曲線・シーンのペーシング報告(narrative のみ、助言専用)
├── editor_notes.md          # 編集メモ + 全巻の変化の表
├── length_report.md         # 分量レポート(length_report.py の実測)
├── book_manifest.json       # EPUB のメタデータ
├── cover.png                # 表紙画像
├── cover_prompt.md          # 表紙プロンプトの記録
└── build_log.md             # ビルドログ

{本のタイトル}-v1.0.0.epub   # 最終成果物(プロジェクトルート、例 — 本のマニフェストの版)
{本のタイトル}-v1.0.0.md     # 本の紹介 markdown(EPUB と同じフォルダ、同じ stem)
```

## ワークフローの詳細

### Phase 1: リサーチ(ファンアウト)

- オーケストレーターがジャンルに合うリサーチャーを**並列に**起動する — tech-book は `web-researcher`・`paper-researcher`・`community-researcher`、そのほかのジャンルはウェブとコミュニティ(学術的な根拠が重要なら論文を追加)
- 各リサーチャーは独立した情報源から資料を集め、`research/*.md` に保存する(保存される — fact-checker が照合する台帳である)
- `research-lead` が結果をまとめて `01_reference.md` を書く

### Phase 2: 執筆計画

- `book-planner` がリファレンスを読んで `02_plan.md` を書く — 読者の道のりから逆算した章の配置、設計の根拠(退けた代案を 2 つ以上)、用語の表記、章ごとのオープニング・クロージング・スキャフォールドの割り当て
- narrative なら `story_bible.md` も一緒に用意する

### Phase 3: 計画の承認

- オーケストレーターが計画と設計の根拠を見せ、ユーザーの承認を受ける(学習ループの「先に予想する」招待を含む)
- 批判的な検討を望めば、`plan-reviewer` が 5 つの軸(カバレッジ、流れ、読者への適合、バランス、重複)で 1 回レビューする → planner が反映する

### Phase 4: 章の執筆(並列のまとまり + まとまりごとの検査)

- 執筆を始めるときに `cover-designer` をバックグラウンドで起動する — 表紙に必要なものは計画の承認時点ですべて決まっている
- 章を連続したまとまり(2〜4 章)に分け、最大 4 人の `chapter-writer` が並列に書く(narrative は 1〜3 章のまとまりを順番に書き、まとまりごとに検査してから次へ進む)。執筆者は有効なプロファイルの `style-checklist.md` を品質基準として書き、計画の割り当て・用語の表記・共有の正典に従い、予定の分量を ±15% の目標とする。正典の外で新しく決めたことは戻り値で報告し、オーケストレーターが `integration_notes.md` に集める
- まとまりが終わるとすぐに検査する: (tech-book)`fact-checker` が事実の主張を `research/*.md` の台帳と照合し、訂正・弱め・削除を直接反映する /(practical)`fact-checker` が安全・健康・法規の事実(食品安全の温度・保存・アレルゲン・旅行の法規)だけを同じ方法で見る /(narrative)`continuity-keeper` が `story_bible.md` と照合して矛盾を直し、bible を更新し、章ごとにペーシングを計測して、最後に `pacing_report.md`(助言専用)を作る。結果が `{NN}_final.md` である
- 検査者が自分で直せない項目だけを `미해소`(未解決)として残し、オーケストレーターが集めて、統合の前に一度にユーザーへ尋ねる
- `editor` が `04_manuscript.md` に統合する — 章の間の整合(まとまりごとに分かれた例の正典、一つの章でだけ訂正された事実)、まとまりの境目のつなぎ、用語の統一、全巻の変化(繰り返されるオープニング・クロージング・口癖)の修正、はじめに・おわりに・参考文献(台帳のまま)・奥付、`book_manifest.json`、`length_report.md`
- ログは役割ごとの単一ファイル(`factcheck_log.md`・`continuity_log.md`)に、章ごとにすぐ追記する(並列の検査者が同時に書くので、シェルの `>>` だけを使う)
- 統合の後の正本は `04_manuscript.md` である — その後の修正は原稿に直接行う
- (practical の料理系)editor が `profiles/practical/partials/conversion-tables.md` の換算表を付録に載せる(英語・日本語の本は、同じ値の `conversion-tables.en.md`・`conversion-tables.ja.md`)

**なぜこの構造なのか。** 現在の Opus モデルは、明確な基準を渡せば自分で点検しながら書く。そこで検査の往復を何重にも重ねる代わりに、執筆者自身には見えにくい二つ — 自分が書いた事実の誤りと、ほかの章との衝突 — だけを独立した検査で拾い、本全体でしか見えない問題は editor と受け入れゲートが 1 回ずつ見る。

### Phase 4.5: 全巻の受け入れ検査(新しいコンテキストのゲート)

- `manuscript-reviewer` が `manuscript-acceptance` スキルで、**editor とは別の新しいコンテキスト**で全巻を判定する(原稿を作った側が自分で承認しない)
- 章がそろっているかと分量、禁止マーカー(`(사실 확인 필요)`・`[리서치 공백]`・`[미완성]`・`[이미지 예정]` と、その英語・日本語の形)、未決の事実と参考文献の台帳照合、用語・voice・変化、相互参照、約束の履行、付属資料、(narrative)連続性を見る
- 判定を `05_acceptance.md` に記録する — **ACCEPT** なら Phase 5 へ、**BLOCK** なら担当者に措置を 1 回送って再判定し、それでも BLOCK ならユーザーが判断する

### Phase 5: EPUB ビルド + 本の紹介

- 表紙は Phase 4 でバックグラウンド起動した `cover-designer` が作る(MCP > API > ImageMagick フォールバックの順)。まだ終わっていなければ、`epub-builder` が表紙に関係しない準備(マニフェストの検証・奥付の調整・本の紹介の下書き)を先に行う
- `epub-builder` が `scripts/build_epub.sh` を呼び出して決定的にビルドする(同梱の `styles/epub.css` を自動で埋め込む — 基本のタイポグラフィと実用書の構造化ブロックのスタイル)
- `pandoc` で `04_manuscript.md` + `cover.png` + `book_manifest.json` を EPUB 3 に変換する
- `epubcheck` がインストールされていれば自動で検証する(`EPUBCHECK_STRICT` は既定でオン)
- EPUB ビルドの直後に、`epub-builder` が `02_plan.md`・`04_manuscript.md`・マニフェストを読み、**本の紹介 markdown**(`{本のタイトル}-v{version}.md`)を EPUB の隣に書く

## 後続の作業

完成した本に修正の依頼が出たら、同じオーケストレーターが処理する。

```
第3章の最初の部分が硬すぎる。書き直して。
```
→ 統合原稿(`04_manuscript.md`)の該当部分だけを直し、受け入れゲートと再ビルドを行う。章全体を書き直す依頼なら、`03_draft_v1.md` としてバックアップしてから、執筆・検査をもう一度通す。

```
表紙をもう少し温かい雰囲気に変えて。
```
→ `cover-designer` を再び呼び出し(`cover_v1.png` としてバックアップ)、`epub-builder` で再ビルドする。

```
計画をもっと入門者向けに立て直して。
```
→ Phase 2〜3 を再実行する。既存の `02_plan.md` は `02_plan_v1.md` としてバックアップする。

再実行のとき、本の版は **minor を上げる**(`v1.0.0` → `v1.1.0`)か、ユーザーが明示的に指定する。このとき変わるのは**本のマニフェストの版**であり、ハーネスのバージョンではない。EPUB の識別子(`urn:uuid:*`)は最初の 1 回だけ発行され、再ビルドでもそのまま保たれる — 版と発行日だけが更新される。

依頼の種類ごとの正確な再実行の範囲(リサーチの補強 → Phase 1、構成・目次の変更 → Phase 2〜3、章の部分修正 → 原稿を直接修正、章全体の書き直し → Phase 4、表紙 → cover-designer + 再ビルド、メタデータ・ライセンス → epub-builder)は、オーケストレーターの**再実行マトリクス**(`book-writing-orchestrator/SKILL.md`)に従う。ジャンルと本の言語は `book_manifest.json` の `genre`・`language` を再利用する(ユーザーが変更を明示しない限り)。

## 運用者の学習ループ

ハーネスはエージェントのパイプラインだけを設計するのではない — **運用者(人間)の判断力が完全な委任で擦り減らないように**、三層の学習ループを一緒に設計している(正典の仕様: [`docs/learning-loop.md`](docs/learning-loop.md))。

1. **流れの中:** 計画を見せる直前の一行の招待「どんな章の流れを期待しますか?」(先に予想し、後で公開する) + 計画に付ける「設計の根拠」(退けた代案を含む) + 完了報告での説明可能性の自問
2. **流れの外:** 完了報告で、ログに基づく**自分で検査する対象**を提案する — factcheck/continuity/acceptance のログが示した弱い箇所を、15〜30 分の大きさで
3. **メタ:** 委任ダイヤル — プロンプトに `모드: 학습` を入れると `learning` モードに切り替わり、最初の章を自分で読む勧めや検査対象 3 つなど、学習の接点が増える。既定は `production`(これまでの動作のまま)

すべての接点は**助言専用で、流れを止めない** — 答えなくてもパイプラインは止まらない。

## カスタマイズ

### ジャンルプロファイル

v1.3.0 から、文体・構造・検査基準はジャンル別のプロファイルで管理される。各プロファイルは `profiles/{genre}/` に三つのファイルで置かれる。

| genre | 対象 | voice を一行で |
|-------|------|----------------|
| `tech-book`(既定) | IT・技術書・最新技術の解説 | Toby の文体 — 一緒に考える先輩開発者(+ 鮮度と事実の規律) |
| `narrative` | 小説・物語 | 見せる散文 — シーン・視点・会話で進める |
| `practical` | 料理・旅行・DIY の実用書 | 明快な案内人 — そのとおりにやればよい手順と安全 |
| `essay` | エッセイ・思索 | 思索する一人称 — 逸話から洞察へ |

- 各プロファイル: `voice.md`(文体)・`scaffolds.md`(構造)・`style-checklist.md`(文体の品質基準 — 執筆者と受け入れゲートが共有する)
- ジャンルの選択: オーケストレーターが Phase 0 でテーマと読者から**自動で判定してから確認する**。プロンプトに `장르: {値}` を入れると直接指定できる。信号が弱ければ `tech-book` が既定
- 選択の規則と自動判定の表は [`profiles/_registry.md`](profiles/_registry.md)
- 確定したジャンルは `book_manifest.json` の `genre` フィールドに記録され、再実行で決定的に再利用される
- 拡張の後続(ジャンル別 fact-checker・構造化 EPUB・小説の連続性追跡)は [`docs/harness-roadmap.md`](docs/harness-roadmap.md)

### 本の言語

本は韓国語(`ko`、既定値)・英語(`en`)・日本語(`ja`)で書ける。指定の方法は二つある。プロンプトに `언어: {値}` を一行入れる(`Language:`・`言語:` でもよい)か、「日本語で本を書いて」「write the book in English」のように依頼の文章ではっきり書く。どちらもなければ、これまでとまったく同じに韓国語の本ができる。プロンプトを英語や日本語で書いただけでは本の言語は変わらない。

```
テーマ: 効果的な SQL クエリチューニング
언어: ja
対象読者: バックエンドのジュニア開発者
このテーマで本を書いて。
```

- **本の言語に従うもの:** 読者が読むすべての文章 — タイトル、章の本文、章見出し(`# 1장.` / `# Chapter 1.` / `# 第1章`)、はじめに・おわりに・参考文献の見出し、奥付、図のキャプション、表紙の文字、本の紹介 markdown
- **韓国語のまま残るもの:** ハーネスの中だけで回るもの — エージェントの指示、計画のひな形、検査ログ、判定文、完了報告
- **分量の単位:** 韓国語と日本語は文字数、英語は単語数で測る(韓国語の基準値 × 0.4)。`length_report.py` と ±15% の目標がその単位を使う
- **EPUB:** マニフェストの `language` が `dc:language` と `<html lang>` に入り、`epub.css` がその言語のフォントスタックを選ぶ。ページ番号の間隔(`chars_per_page`)の既定値も言語に従う — `ko` 700、`ja` 600、`en` 1500
- **文体プロファイル(暫定):** 現在のジャンルプロファイルは韓国語の文体規則である。英語・日本語専用のプロファイルができるまで、執筆者はプロファイルの構造と意図だけを取り入れ、韓国語の語尾の規則は移さない([`profiles/_registry.md`](profiles/_registry.md) の「다른 언어로 쓸 때」)
- 言語別の表記(見出し・奥付のラベル・作業マーカー・単位)の単一の出所は [`profiles/_languages.md`](profiles/_languages.md)
- 確定した言語は `book_manifest.json` の `language` に記録され、再実行でそのまま使われる

### 文体の調整

特定のジャンルのトーンを変えるには、その `profiles/{genre}/voice.md`(と `scaffolds.md`・`style-checklist.md`)を修正する。`tech-book` の根はルートの `toby-book-writing-style.md` であり、後方互換のために残してある。新しいジャンルを追加するには、`profiles/{新ジャンル}/` に三つのファイルを作り、`profiles/_registry.md` の表に行を追加する。

### 著者名の変更

著者の既定値は `Toby-AI` である。ほかの著者で書きたいなら、二つの方法のどちらかを選ぶ。

**方法 1. プロンプトで指定する(一回限り、推奨)**

本を書く依頼に `저자: {名前}` を一行追加する。オーケストレーターが Phase 0 でこの値を取り込み、`book_manifest.json` と表紙のメタにそのまま反映する。

```
テーマ: 効果的な SQL クエリチューニング
저자: Jane Doe
対象読者: バックエンドのジュニア開発者
このテーマで本を書いて。
```

**方法 2. 既定値そのものを置き換える(繰り返し使う場合)**

すべての本で新しい既定の著者を使うには、ハーネスのファイルにある `Toby-AI` を一貫して置き換える:

- `.claude/skills/book-writing-orchestrator/SKILL.md` — description と Phase 0・Phase 5 のメタデータ
- `.claude/agents/editor.md`、`.claude/skills/book-editing/SKILL.md` — `book_manifest.json` テンプレートの `"author"` の既定値
- `.claude/agents/cover-designer.md`、`.claude/skills/cover-design/SKILL.md` — 表紙の著者表記の既定値
- `.claude/skills/epub-build/scripts/build_epub.sh` — マニフェストが空のときのフォールバック

`epub-builder` と `build_epub.sh` はマニフェストの値をそのまま使うので、マニフェストにユーザー指定の著者が入っていれば、このフォールバックは働かない。

### エージェント・スキルの追加/修正

新しい役割(例: `translator`)を追加するには:

1. `.claude/agents/translator.md` を作る(中心の役割、作業の原則、プロトコル)
2. `.claude/skills/translate/SKILL.md` を作る(description は押しを強く)
3. オーケストレーター(`book-writing-orchestrator/SKILL.md`)の Phase 構成に組み込む
4. `CLAUDE.md` の変更履歴の表に記録する

## ディレクトリ構造

```
book-writer/
├── CLAUDE.md                        # ハーネスへのポインタ + 変更履歴(新しいセッションで自動読み込み)
├── README.md                        # 韓国語の README(README.en.md・README.ja.md は翻訳版)
├── VERSION                          # ハーネスのバージョンの単一の出所
├── toby-book-writing-style.md       # tech-book プロファイルの根(後方互換)
├── profiles/                        # ジャンル別の文体プロファイル(v1.3.0+)
│   ├── _registry.md                 # ジャンル一覧 + 自動判定の規則
│   ├── _languages.md                # 本の言語(ko・en・ja)ごとの表記と単位(v2.3.0+)
│   ├── tech-book/                   # voice.md / scaffolds.md / style-checklist.md
│   ├── narrative/                   # 〃
│   ├── practical/                   # 〃
│   └── essay/                       # 〃
├── docs/
│   ├── harness-roadmap.md           # 拡張の後続バックログ
│   └── learning-loop.md             # 運用者の学習ループの正典仕様(v1.9.0+)
├── .gitignore                       # .omc などツールのローカルファイルを除外(本の成果物はバージョン管理の対象)
└── .claude/
    ├── agents/                      # 14 個のエージェント定義(役割カード — 手順はスキルが単一の出所)
    │   ├── research-lead.md         # リサーチのまとめ
    │   ├── web-researcher.md
    │   ├── paper-researcher.md
    │   ├── community-researcher.md
    │   ├── book-planner.md
    │   ├── plan-reviewer.md         # 依頼があれば計画を 1 回批評
    │   ├── chapter-writer.md
    │   ├── style-guardian.md        # 依頼があれば文体を点検
    │   ├── fact-checker.md          # tech-book の事実検証 + practical の安全事実の検証
    │   ├── continuity-keeper.md     # narrative の連続性追跡(v1.7.0+)
    │   ├── editor.md
    │   ├── manuscript-reviewer.md   # 全巻の受け入れゲート(Phase 4.5、v1.8.0+)
    │   ├── cover-designer.md
    │   └── epub-builder.md
    └── skills/                      # オーケストレーター + 14 個の専門スキル
        ├── book-writing-orchestrator/   # 最上位のワークフロー
        ├── research-coordination/
        ├── web-research/
        ├── paper-research/
        ├── community-research/
        ├── book-planning/
        ├── plan-review/
        ├── chapter-writing/
        ├── style-review/
        ├── fact-check/              # tech-book の事実検証(v1.4.0+)
        ├── continuity-check/        # narrative の連続性検査(v1.7.0+)
        ├── book-editing/
        │   └── scripts/             # length_report.py(分量の実測)· manuscript_lint.py(マーカー・構造の点検)· book_lang.py(言語の表)
        ├── manuscript-acceptance/   # 全巻の受け入れゲート(Phase 4.5、v1.8.0+)
        ├── cover-design/
        └── epub-build/
            ├── scripts/
            │   ├── build_epub.sh
            │   └── add_page_list.py # ページ番号(v2.2.0+)
            └── styles/
                └── epub.css        # 基本のタイポグラフィ + 構造化ブロックのスタイル(v1.5.0+)
```

## データの受け渡しの規則

| 方式 | 用途 |
|------|------|
| ファイル(`{slug}/`) | Phase 間の成果物の受け渡し、監査の記録 |
| 戻り値 | 各エージェントが成果物のパス・未解決の項目・ユーザーの判断が必要な事項を短く報告する |

チームツール(`TeamCreate`・`SendMessage`)は使わない。エージェント間の調整はすべてファイルで行う。

ファイル名の規約: Phase の主な成果物は `{NN}_{artifact}.md`(NN = Phase 番号)。章は `chapters/{NN}_draft.md`・`{NN}_final.md`(NN = 章番号)。ログ・マニフェスト・表紙・レポートなどの副産物は、役割ごとの固定のファイル名(`factcheck_log.md`・`continuity_log.md`・`book_manifest.json`・`length_report.md` など)を使い、分割しない。

## トラブルシューティング

### "pandoc: command not found"
```bash
brew install pandoc
```

### EPUB のサイズが 50KB 未満だと警告される
原稿が短すぎるか、章の変換に失敗した可能性がある。`{slug}/build_log.md` と `.pandoc_err` を確認する。原稿が本当に短い(見本・テスト)なら無視してよい。

### `epubcheck` が失敗する
EPUB は生成されるが、標準に反する箇所がある。`{slug}/.epubcheck.log` を読み、問題の箇所を修正する。ほとんどは `<script>` タグ、禁止された名前空間、変換器が HTML タグとして読んでしまう本文中の `<名前>` のような、マークダウンのソースの問題である。

### 章の下書きがプロファイルの文体と違って見える
まず `05_acceptance.md` の (d) の判定を見る。その章を指定して文体の点検を頼めば、`style-guardian` が 1 回整える。複数の本で同じずれが繰り返されるなら、`profiles/tech-book/voice.md`・`style-checklist.md` の該当の規則があいまいなので、具体的な例を補う。

### 表紙画像の生成に失敗する
1. 画像生成 MCP/API がつながっていなければ ImageMagick のフォールバックを使う → 単純なタイポグラフィの表紙ができる
2. ImageMagick もなければ、`brew install imagemagick` の後に再実行する
3. 品質が足りなければ、`cover-designer` の再実行を頼む

### 「book-writing-orchestrator スキルが起動しない」
プロンプトに「本を書いて」「책 써줘」「EPUB」のような語句があるか確認する。単純な質問(例: 「このハーネスは何?」)で起動しないのは正常である。強制的に起動するには `/book-writing-orchestrator` を直接呼び出す。

## 進化の規則

ハーネスは**静的な成果物ではなく、進化するシステム**である。

- 実行の完了後にユーザーのフィードバックがあれば、該当のエージェント・スキルを修正する
- 変更は `CLAUDE.md` の変更履歴の表に記録する
- 同じ種類のフィードバックが 2 回以上繰り返されたら、構造的な修正を検討する
- 推奨のブランチ戦略: 実験は `harness` ブランチで行い、安定したら `main` にマージする

## ライセンス

MIT License。全文は [LICENSE](LICENSE) を参照。

## クレジット

- 著者: Toby-AI(AI の著者ペルソナ)
- ハーネスの設計: Toby Lee + Claude Opus 4.7
