# 技術手帳

[技術手帳を開く](https://treeai-works.github.io/gijutsu-techo/)　・　[AIと使う](https://treeai-works.github.io/gijutsu-techo/ai/)　・　[テキスト版のテーマ索引](https://treeai-works.github.io/gijutsu-techo/llms.txt)　・　[サイトマップ](https://treeai-works.github.io/gijutsu-techo/sitemap.xml)

技術者のための日本語の知識集です。単位の読み方から設備設計、施工、検査まで、一つの疑問を一つの記事で扱います。電気・建築・設備を中心に、分野をまたぐ技術や情報技術の基礎も掲載しています。

制作・運営　TreeAI Works

## 一度で保存する

- [サイト一式のZIP](https://treeai-works.github.io/gijutsu-techo/gijutsu-techo.zip) をすべて展開し、最初の階層の「index.html」を開きます。HTML、検索用スクリプト、スタイル、画像、専用の索引、工事別チェック、原稿JSON、単体版HTMLを含みます。外部の原典はリンク先で確認してください。
- [AI用の全文テキスト](https://treeai-works.github.io/gijutsu-techo/llms-full.txt) を保存して添付すると、テーマごとにURLを渡す手間が省けます。全記事の本文、出典、確認例、工事別の記事番号、GHPの設計照合を収録しています。ZIP内の同名ファイルも使えます。
- [使い方・読み取り確認](https://treeai-works.github.io/gijutsu-techo/start/) はスクリプトなしで読める小さなページです。AIに資料番号と掲載例の題名を尋ねると、この入口を参照できたかを確認できます。個別のページやファイルが読めるかは利用環境によります。
- [PC・スマートフォンの画面見本](preview-20261227.png) はデザインを画像で伝えたいときに使えます。

質問例　「今回の条件に関わる記事番号・出典名・適用条件と、図面や積算で照合する内容を示してください。実際に参照した範囲を明記し、未確認の原典と判断に必要な資料を挙げてください。」

このページの「Code → Download ZIP」は編集用のソースです。ブラウザーで読めるサイト一式は上記の配布用ZIPです。

## 改修設計と既設流用

[改修設計の手引き](https://treeai-works.github.io/gijutsu-techo/renovation/)は既存遡及・既設流用・設計計算・工事区分などを扱います。法令、通知・質疑、契約、照合例を区別し、工事ごとの確認順からチェック表へ移れます。記事データは `renovation-*.json` の4ファイルです。記事番号とテーマ先頭の番号を維持して追加してください。

[ケーブルの許容電流表](https://treeai-works.github.io/gijutsu-techo/ampacity/)はページと条件の案内です。SFCCの2024年9月表記のカタログと日本電線工業会の改正案内を参照し、低圧用の2026年改正版や内線規程との数値の一致は未確認です。

## 電気設備工事の設計と積算

[電気設備工事の索引](https://treeai-works.github.io/gijutsu-techo/electric/)には、電技解釈、数量積算、国の改修、東京都と国の標準仕様をまとめました。設計と積算の15分野から、テーマ別の本文、原典、工事別チェックを開けます。標準仕様書の絞り込みでは国の電気改修を独立して選択できます。

電気設備の追加原稿は electric-design.json（電技解釈・数量積算・国の改修）、electric-power.json（受変電・電源）、electric-devices.json（照明・配線・動力等）、electric-comms.json（通信・防災）です。テーマを追加するときは build.py の electric_blocks に先頭記事のIDを登録してください。

## GHP空調更新の設計照合

[最優先10件](https://treeai-works.github.io/gijutsu-techo/ghp/) ・ [優先31件](https://treeai-works.github.io/gijutsu-techo/ghp/priority/) ・ [全110件](https://treeai-works.github.io/gijutsu-techo/ghp/all/)

設計者向けの納品前チェックシートです。機器・回路、電源経路、数量差分の3表で機械図、電気図、計算書と積算を突き合わせます。★は設計上の優先順位です。都の仕様は採用の有無・版・特記を、地域の取扱いは管轄と適用時点を確認してください。

各章と各優先度の本文は静的HTMLで読めます。URLの末尾に `check.txt` を付けるとテキスト版になります。ウェブ版の「5件ずつ渡す」で本文と依頼文を区切ってコピーできます。個別の設計資料をサイトに送る機能はありません。

シートは通常の記事件数とは別に管理します。`ghp.json` を編集し、`python3 build.py` で章別ページ・優先度別ページ・テキスト版と記事からのリンクを再生成します。項目番号は既存の参照先を維持してください。

## 調べる

- [標準仕様書から探す](https://treeai-works.github.io/gijutsu-techo/specs/)では、東京都の電気・機械（令和8年4月版）、国の公共建築工事標準仕様書の電気・機械・建築（令和7年版）を切り替え、条項や設備名で検索できます。国の機械は11月5日修補版を使用しています。採用図書と特記を優先し、改修工事では該当する仕様書から適用・準用の範囲を確認してください。
- [都の空調更新](https://treeai-works.github.io/gijutsu-techo/review/?work=spec-tokyo-air)と[国の空調・換気](https://treeai-works.github.io/gijutsu-techo/review/?work=spec-gov-air)は別々に選べます。事例索引と標準仕様書索引で共有用の検索URLを作る場合は、検索語が含まれます。

- [監査と事故から学ぶ](https://treeai-works.github.io/gijutsu-techo/cases/)で、工事監査・会計検査・事故の別、工程、公表元から事例を絞り込めます。公表された経緯と技術手帳の確認例を区別し、個別の監査意見、過去の積算基準、推定原因を別の工事にそのまま当てはめないでください。
- 事例に基づく工事別チェックは[学校の空調更新](https://treeai-works.github.io/gijutsu-techo/review/?work=cases-hvac)、[受変電更新と停電](https://treeai-works.github.io/gijutsu-techo/review/?work=cases-power)、[積算・見積査定](https://treeai-works.github.io/gijutsu-techo/review/?work=audit-cost)から始められます。

- [消防審査の索引](https://treeai-works.github.io/gijutsu-techo/fire/)から、東京消防庁の『予防事務審査・検査基準』をもとにした記事を検索できます。Ⅰは2026年7月13日、Ⅱ・Ⅲは2026年3月16日現在の掲載版を参照しています。東京消防庁管内の審査上の運用を扱います。◆印の行政指導を法令上の要求と区別してください。
- 工事別にまとめて読む場合は[学校の空調改修](https://treeai-works.github.io/gijutsu-techo/review/?work=school-air)、[停電・電源切替](https://treeai-works.github.io/gijutsu-techo/review/?work=shutdown)、[天井・間仕切り](https://treeai-works.github.io/gijutsu-techo/review/?work=ceiling)を利用できます。

- [工事別チェック](https://treeai-works.github.io/gijutsu-techo/review/)では工事条件を組み合わせ、重複を除いた確認項目を印刷したり、AIに渡す質問と記事URLをコピーしたりできます。チェックはページ内のみで有効です。共有URLには選択条件と観点のみが含まれます。
- [方針・指針と設計基準](https://treeai-works.github.io/gijutsu-techo/guides/)は東京都、東京消防庁、国の指針と国土交通省『建築設備設計基準』の公開本文を扱います。適用範囲と版を確認し、行政指導、調達条件、手引きの事例を分けて参照してください。[改定履歴](https://treeai-works.github.io/gijutsu-techo/guides/#changes)は主な変更・経過措置の抜粋です。

- [告示索引](https://treeai-works.github.io/gijutsu-techo/notices/)では受変電設備、空調設備、配線配管、構内電路から記事を探せます。年・発出元・告示番号や設備名で検索でき、各記事から参照条項を確認できます。複数分野にまたがる記事は索引では主分野に一度だけ掲載し、記事一覧では複数のタグで探せます。
- 告示を直接参照する記事には「告示」と主分野のタグを付け、参照名に年・発出元・番号を記載します。複数の分野タグを使う場合は主分野を先に置きます。改正前の資料を使う場合は改正告示を併記し、適用時期を確認してください。

- 「基礎」「実務」「細則」で内容を絞り、分野・工程・出典とタグを組み合わせて検索できます。例えば「#コンサル向け #電源 GHP」と入力すると、両方のタグを持ち、GHPに関係する記事が見つかります。
- 公共工事タグは発注条件や公共仕様を扱う記事の目印です。条件が個々の案件に当てはまるかは、契約で採用された資料の版、該当条項、特記、機種を基に判断してください。
- 記事とテーマの本文・参照資料は静的HTMLに含まれます。[電力の基礎](https://treeai-works.github.io/gijutsu-techo/t/w01.html)や[単位の読み方](https://treeai-works.github.io/gijutsu-techo/t/u01.html)のように、テーマごとに固定URLがあります。
- ウェブ参照に対応したAIにURLと質問を渡せます。閲覧が制限される場合は、必要な本文・質問・出典をまとめてコピーできます。サイトからAIへの送信や利用者の資料のアップロードは行いません。しおりは利用者のブラウザ内に保存されます。別のブラウザやドメインには引き継がれません。

## 記事の追加と公開

従来の標準仕様書の追加原稿は specs.json です。都電気は pe、都機械は pm、国電気は ne、国機械は nm、国建築は na で始まる記事番号を使います。出典に編・条項・PDF上のページを記載し、工事別チェックの spec_sets も更新します。条文の要点と照合のポイントは改行で分けます。

監査と事故の追加原稿は cases.json です。本文は公表された事例と編集上の確認例の2段落を改行で分け、個別の参照先とページ・項番を添えます。新規テーマは build.py の case_sections に、確認項目は case_sets に登録してください。関連する解説テーマがある場合は case_topics に先頭記事のIDを指定します。

1. 原稿は `articles.json` と消防審査の追加記事用の `fire.json` にあります。消防審査の新しいテーマには、先頭記事のIDを `build.py` の `fire_areas` に登録してください。固定の `id`、分野 `trade`、テーマ `group`、工程 `phase`、タイトル `title`、解説 `body`、参照資料名とURLの組 `refs`、質問例 `ask`、解説の区分 `kind`、分類 `level`、タグ配列 `tags` を登録します。新たな出典や分野は `build.py` の出典判定や分野一覧にも追加してください。
2. 一度公開したIDを再利用しないでください。テーマURLはそのテーマの先頭記事のIDに対応するため、既存テーマに追加するときは先頭記事を維持してください。
3. Python 3.11以降で `python3 build.py` を実行します。標準ライブラリのみで公開用の `docs` と単体版 `GijutsuTecho.html` を生成します。単体版では外部のページURLを共有する代わりに本文をコピーできます。
4. `docs/index.html` がトップ、`docs/n/` が個別記事、`docs/t/` がテーマ別本文、`docs/notices/` が告示索引、`docs/specs/` が標準仕様書索引、`docs/guides/` が方針・指針、`docs/review/` が工事別チェック、`docs/ai/` がAI向けの案内と索引です。配信先を変更するときは `build.py` の `site` とこの案内のリンクを変更し、再生成してください。
5. 初回はリポジトリの「Settings → Pages → Build and deployment」で「Source」に「GitHub Actions」を選択します。`main` の更新時に `.github/workflows/pages.yml` がサイトを再生成し、`docs/` の中身だけを GitHub Pages に公開します。「Actions」から `main` を指定して再実行することもできます。ビルドで生成したファイルはリポジトリに含めません。配布用ZIP・全文・軽量ページ・サイトマップは distribution.py が毎回生成します。原稿ファイルを増やす際は SOURCE_FILES も更新してください。画面見本は日付付きの静止画です。デザイン変更時は見本と日付を合わせて更新します。
6. 公開前に記事・索引・共有用URLのリンク切れや誤りがないか確認してください。公開用のファイルや変更履歴に個人情報や認証情報を含めないよう、原稿と生成結果に加え、コミットの作成者名・メールアドレスも確認してください。メールアドレスの公開を避けるには、GitHub が提供する `noreply` アドレスを使用します。

## 編集方針

公開資料を基に生成AIを使って編集した非公式の試作版です。全記事の専門家による査読は未実施です。法令、技術基準の解釈、標準仕様、実務上の提案、特定の製品の条件を区別し、適用範囲は原典で確認してください。図は説明用のイメージです。

誤りの指摘には記事番号と公開資料の版・条項を添えてください。非公開の図面、個人情報、具体的な案件情報は投稿しないでください。
