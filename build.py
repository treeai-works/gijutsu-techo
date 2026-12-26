from pathlib import Path
import json,html,re,collections,shutil
root=Path(__file__).parent.resolve()
out=root/'docs'
out.mkdir(exist_ok=True)
def read(name):return (root/name).read_text(encoding='utf-8')
def write(path,s):path.write_text(s,encoding='utf-8')
def esc(t):return html.escape(t,quote=True)
data=json.loads(read('articles.json'))
assert len(set(x['id'] for x in data))==len(data)
assert all(re.fullmatch('[a-z][0-9]+',x['id']) and all(u.startswith('https://') for l,u in x['refs']) for x in data)
css,js=read('style.css'),read('app.js')
logo='<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="9" fill="#073d41"/><path d="M8 9l11 4v19L8 28ZM32 9l-10 4v19l10-4Z" fill="none" stroke="#e2f4ed" stroke-width="1.8" stroke-linejoin="round"/><path d="m22 5-9 16h6l-1 12 10-17h-6Z" fill="#ffbd5f" stroke="#073d41" stroke-width="1.2"/></svg>'
paths={'pin':'M6 4Q6 3 7 3H17Q18 3 18 4V21L12 17 6 21Z','all':'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z','search':'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15.5 15.5 21 21','go':'M14 3H21V10M21 3 11 13M10 5H4V20H19V14','down':'M6 9l6 6 6-6','print':'M6 8V3h12v5M6 17H3V8H21V17H18M6 14H18V21H6zM17 11h1','copy':'M9 9h12v12H9zM15 6V3H3V15H6','link':'M8 12l-3 3a4 4 0 0 0 6 6l4-4M16 12l3-3a4 4 0 0 0-6-6L9 7M8 16l8-8','ask':'M4 4h16v13H9L4 21zM8 9h8M8 12h5','folder':'M3 6V4h7l2 3h9v13H3zM3 10h18','電気設備':'M14 2 4 14h7l-1 8 10-13h-7Z','通信・防災':'M12 5V3M3 17h18l-2-3v-3a7 7 0 0 0-14 0v3zM10 20q2 3 4 0','空調・換気':'M2 8h12a3 3 0 1 0-3-3M5 12h14a2 2 0 1 0-2-2M2 16h11a3 3 0 1 1-3 3','給排水衛生':'M12 2C10 6 5 10 5 14a7 7 0 1 0 14 0c0-4-5-8-7-12ZM8 14q0 3 3 4','建築':'M2 21h20M4 21V3h11v18m0-13h5v13M8 7h3M8 11h3M8 15h3M9 21v-2','構内外構':'M3 20 9 4M21 20 15 4M12 5v2m0 4v2m0 4v3'}
paths['技術共通']='M4 4h16v16H4zM4 9h16M9 9v11M13 13h3M13 16h3'
paths['tag']='M3 3h9l9 9-9 9-9-9zM8 7a1 1 0 1 1-1 1 1 1 0 0 1 1-1'
paths['spark']='M10 3c1 7 2 8 8 9-6 1-7 2-8 9-1-7-2-8-8-9 6-1 7-2 8-9ZM18 2v6M15 5h6'
def i(k):return '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[k]+'"/></svg>'
def anchor(url,txt):return f'<a href="{esc(url)}" target="_blank" rel="noreferrer noopener">{esc(txt)}{i("go")}</a>'
trades=['すべて','電気設備','通信・防災','空調・換気','給排水衛生','建築','構内外構','技術共通']
site='https://treeai-works.github.io/gijutsu-techo/'
levels=['基礎','実務','細則']
priority=['公共工事','コンサル向け','施工者向け','保全向け','情報技術']
tagcounts=collections.Counter(t for x in data for t in x['tags'])
taglist=priority+[k for k,c in tagcounts.most_common() if k not in priority]
assert all(x['trade'] in trades[1:] and x['level'] in levels and x['refs'] and x['tags'] and len(set(x['tags']))==len(x['tags']) for x in data)
assert all(re.fullmatch(r'[ぁ-んァ-ヶー・一-龥々a-zA-Z0-9]+',t) for t in taglist)
def origin(url):
    host=url.split('/')[2]
    if host=='www.zaimu.metro.tokyo.lg.jp':return '東京都'
    if host=='www.mlit.go.jp':return '国交省'
    if host.endswith('meti.go.jp'):return '経産省'
    if host.endswith('nist.gov') or host.endswith('rfc-editor.org'):return '規格・技術資料'
    if host=='www.tepco.co.jp':return '電力会社'
    if host in ['hvac.panasonic.com','www.se.com','socialsolution.omron.com']:return 'メーカー'
    raise ValueError('出典を登録してください '+host)
def htmlpage(content,port=False,title='',prefix='',index=False,ai=False):
    base='' if port or index else prefix+'index.html'
    aiurl='#ai' if port else prefix+'ai/'
    nav=f'<header><div class="top wrap"><a class="brand" href="{base}#all">{logo}技術手帳</a><nav aria-label="メイン"><a class="{"current" if index else ""}" href="{base}#all">記事一覧</a><a href="{base}#themes">テーマ別</a><a class="aiNav {'current' if ai else ''}" href="{aiurl}">AIと使う</a><a href="{base}#sources">資料<span class="long">一覧</span></a><a href="{base}#about"><span class="long">サイト</span>案内</a></nav><a href="{base}#saved" class="bt" id="saved" aria-label="しおりを開く">{i("pin")}<span class="saveword">しおり</span><span class="pinNum">0</span></a></div></header>'
    fulltitle=esc(title)+' ｜ 技術手帳' if title else '技術手帳 ｜ 基礎から細則まで、技術者のための知識集'
    description=(esc(title)+'。' if title else '')+'技術手帳は電気や建築、設備、情報技術の基礎と実務を解説する個人サイト。テーマのURLをAIに渡して、原典と適用条件を確認できます。'
    style='<style>'+css+'</style>' if port else f'<link href="{prefix}style.css?v=02" rel="stylesheet">'
    script='<script>'+js+'</script>' if port else f'<script src="{prefix}app.js?v=02"></script>'
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#09383c"><meta name="description" content="{description}">
<title>{fulltitle}</title>{style}</head>
<body data-build="{'offline' if port else 'pages'}">{nav}
{content}
<footer><div class="wrap"><span>技術手帳　／　非公式の個人制作資料・試作版<br>公開資料を基に生成AIで作成。適用条件は原典や個別の仕様でご確認ください。</span><span><span lang="en">TreeAI Works</span><br>編集日　2026.12.26</span></div></footer>
<button type="button" class="toplink" hidden aria-label="先頭に戻る">{i('down')}</button>
<div role="status" id="toast" hidden></div><dialog><b>AIに渡す内容・参照情報</b><p>自動コピーが使えないため、下の文章を選択してコピーしてください。</p><textarea aria-label="コピーする内容" readonly></textarea><button class="bt">閉じる</button></dialog>
{script}</body></html>'''
def tag(x):
 k=x['kind']
 org='東京都' if '東京都' in x['refs'][0][0] else '国交省' if '国土交通省' in x['refs'][0][0] else ''
 if any('国土交通省' in l for l,u in x['refs']) and any('東京都' in l for l,u in x['refs']): org='国・都'
 sty='base' if k=='基礎解説' else 'p' if k=='メーカー例' else 'i' if k=='実務メモ' else 'r' if not org else 'n' if org=='国交省' else ''
 tp='計算例' if k=='基礎解説' else (org+'・' if k=='標準仕様' else '')+k
 return f'<div class="tags"><span class="type {sty}">{esc(tp)}</span><span class="lv">{esc(x["level"])}</span><span class="cat">{esc(x["group"])}</span><span>{esc(x["phase"])}</span><span class="code">{x["id"].upper()}</span></div>'
def pin(x):return f'<button type="button" class="pin" aria-label="しおり" data-id="{x["id"]}">{i("pin")}</button>'
def inner(x,stand=False,port=False):
    r=x['refs'];title=x['title'];ident=x['id']
    tokyo=any('東京都' in l for l,u in r)
    ref=''.join(anchor(u,l) for l,u in r)
    caveat={'基礎解説':'数値は考え方を示す例です。機器や資料で使っている単位と測定条件を確認してください。','標準仕様':'標準仕様の解説です。採用された発注者・版・特記と適用範囲を確認してください。','実務メモ':'実務上の照合例です。参照資料に関連する確認方法を示しています。','メーカー例':'掲載機種に関する例です。採用機種の説明書で再確認してください。','技術基準の解釈':'省令の技術的要件を満たす方法を示した解釈の一例です。適用時点の改正を確認してください。'}[x['kind']]
    paras=''.join('<p>'+esc(p)+'</p>' for p in x['body'].split('\n'))
    if not stand:
        more=f'<a href="n/{ident}.html">{i("go")}個別ページを開く</a>' if not port else f'<a href="#{ident}">{i("link")}この記事を表示</a>'
        if not port:more+=f'<a href="t/{topics[x["group"]]}.html">同じテーマをまとめて読む</a>'
    else:more=f'<button class="printer">{i("print")}印刷</button>'
    if not port:more+=f'<button class="copyUrl" data-href="{"../" if stand else ""}n/{ident}.html">{i("link")}記事URLをコピー</button>'
    taglinks=''.join(f'<a href="{"../index.html" if stand else ""}#tag-{esc(t)}">#{esc(t)}</a>' for t in x['tags'])
    contextual='' if port else f'<button class="bt copyQuestion" data-href="{"../" if stand else ""}n/{ident}.html">{i("link")}URLと質問をコピー</button>'
    return f'''<div class="inner"><div class="text">{paras}</div><div class="rule">{caveat}</div>
<div class="refs"><b>{"関連する公表資料" if x["kind"]=="実務メモ" else "原典・参照箇所"}</b>{ref}{"<small>東京都財務局出典</small>" if tokyo else ""}</div>
<div class="taglinks">{taglinks}</div><section class="ask"><strong>{i("ask")}AIに聞くなら</strong><p>{esc(x["ask"])}</p>
<div class="buttons"><button class="bt primary copyAsk">{i("copy")}本文と質問をコピー</button>{contextual}</div></section><div class="linkrow">{more}</div></div>'''
def card(x,port):
 org=' '.join(dict.fromkeys(origin(b) for a,b in x['refs']))
 ident=x['id']
 return f'''<details class="entry record" id="{ident}" data-id="{ident}" data-level="{x['level']}" data-tags="{esc(' '.join(x['tags']))}" data-layer="{"実務メモ" if x['kind']=="実務メモ" else "技術解説"}" data-group="{esc(x['group'])}" data-phase="{x['phase']}" data-org="{org}" data-trade="{x['trade']}">
<summary>{tag(x)}<h3 class="topic">{esc(x['title'])}</h3><p class="peek" aria-hidden="true">{esc(x['body'].split(chr(10))[0])}</p>{pin(x)}<span class="chev">{i("down")}</span></summary>
{inner(x,port=port)}</details>'''
def options(names):return ''.join('<option value="'+v+'">'+(v if v!='すべて' else '全分野')+'</option>' for v in names)
def sources():
 links=[
 ('東京都財務局｜東京都標準仕様書・標準図の配布ページ','https://www.zaimu.metro.tokyo.lg.jp/kenchiku/eizen/siyousho_enasi'),
 ('東京都電気設備工事標準仕様書 令和8年版','https://www.zaimu.metro.tokyo.lg.jp/documents/d/zaimu/r8-tmg-elec-standard-spec-pdf'),
 ('東京都機械設備工事標準仕様書 令和8年版','https://www.zaimu.metro.tokyo.lg.jp/documents/d/zaimu/r8-tmg-mech-standard-spec'),
 ('国土交通省｜公共建築工事標準仕様書（電気設備工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888825.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（電気設備工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888847.pdf'),
 ('国土交通省｜公共建築工事標準仕様書（機械設備工事編）令和7年版・修補版','https://www.mlit.go.jp/gobuild/content/001967513.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（機械設備工事編）令和7年版・修補版','https://www.mlit.go.jp/gobuild/content/001967517.pdf'),
 ('国土交通省｜公共建築工事標準仕様書（建築工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888816.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（建築工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888823.pdf'),
 ('経済産業省｜電気事業法 告示・内規等（電気設備の技術基準の解釈）','https://www.meti.go.jp/policy/safety_security/industrial_safety/law/denjikokuji.html')]
 for x in data:
    if x['kind'] in ('メーカー例','基礎解説'):
        for title,url in x['refs']:
            if not any(url.split('#')[0]==j.split('#')[0] for a,j in links):
                links.append((title.split(' 電源')[0],url))
 return '<section class="extra panel" id="sources" hidden><a class="back" href="#all">← 記事一覧</a><h1>資料一覧</h1><p>各記事に判断の根拠となる資料と該当箇所を掲載しています。PDFのページ指定が効かない場合は、条番号や表番号で検索してください。都の仕様書に関する解説は東京都財務局出典です。</p><ul>'+''.join('<li>'+anchor(u,l)+'</li>' for l,u in links)+'</ul></section>'
groups=list(dict.fromkeys(x['group'] for x in data))
topics={g:next(x['id'] for x in data if x['group']==g) for g in groups}
about='''<section id="about" class="extra panel" hidden><a class="back" href="#all">← 記事一覧</a><h1>技術手帳について</h1>
<p>図面やカタログを読んでいて「この場合も同じでいいの？」と迷ったときに、判断の根拠を探せる技術者のための個人サイトです。電気・建築・設備を中心に、情報技術の単位や分野をまたぐ基礎知識も扱います。</p>
<h2>自分に合う記事を探す</h2><p>「基礎」は用語や数字の読み方、「実務」は設計や現場での照合例、「細則」は仕様の例外や機種別の条件を中心に扱います。タブは読みたい内容の目安です。</p>
<p>空白で区切ると、すべての語を含む記事を表示します。「サーモシール」などの通称や「#電源 GHP」のような検索も使えます。複数のタグを選ぶと、すべてに当てはまる記事が残ります。記事中のタグを開くとそのタグだけで探し直せます。</p>
<h2>タグと適用条件</h2><p>「コンサル向け」には設計・積算・工事監理の確認点も含みます。「公共工事」は公共の仕様や発注条件が主題の記事です。タグは探すための目印です。タグの有無だけで個別の工事への適用は決まりません。</p>
<p>国や自治体の標準仕様書は、採用の有無、版、特記、対象範囲を確認してください。民間の案件にも同じ条件が当てはまるとは限りません。メーカー例は対象製品に限って読み、法令、技術基準の解釈、契約仕様、実務上の提案を区別してください。</p>
<h2>編集と情報の取り扱い</h2><p>公開資料を基に生成AIで編集した非公式の試作版です。専門家による全記事の査読は未実施です。数値や条件は原典を参照し、安全に関する判断は有資格者や設備の管理者と行ってください。</p>
<p>サイトからAIへの自動送信や資料のアップロードは行いません。しおりは記事番号だけをブラウザに保存し、検索はページ内で行います。保存できない場合、しおりは画面を閉じると消えます。アクセス解析・広告はありません。配信元やリンク先のアクセス記録は各サービスの方針によります。業務で使うときは所属先の規程を確認し、非公開情報や個人情報は入力しないでください。</p>
<p class="legal">技術手帳　試作版 0.2　／　編集日 2026年12月26日</p></section>'''
def members(group):return [x for x in data if x['group']==group]
def sharebar(href,subject):
    return f'''<div class="sharebar"><button class="bt primary copyUrl" data-href="{href}">{i('link')}AIに渡すURLをコピー</button><button class="bt copyQuestion" data-href="{href}" data-subject="{esc(subject)}">{i('ask')}URLと質問をコピー</button></div>'''
def ai_page(port=False):
    # All destinations and their subjects are in the initial document, without client-side routing.
    directory=[]
    pinned=['単位の読み方','電力の基礎','GHPの電源','受変電']
    for g in list(dict.fromkeys([v for v in pinned if v in groups]+groups)):
        records=members(g);code=topics[g];trade='・'.join(dict.fromkeys(x['trade'] for x in records))
        path='#group-'+code if port else '../t/'+code+'.html'
        titles=''.join('<li>'+esc(x['title'])+'</li>' for x in records)
        extras=' '.join(dict.fromkeys(t for x in records for t in x['tags']+[x['level'],x['id']]))
        btns='' if port else sharebar(path,g)
        directory.append(f'''<section class="ai-entry" data-terms="{esc(extras)}"><small>{trade}　/　{len(records)}件</small>
<h2><a href="{path}">{esc(g)} {i('go')}</a></h2><ul>{titles}</ul>{btns}</section>''')
    if port:
        start='<section class="extra panel" id="ai" hidden>';back='#all'
        note='単体版では、下の一覧からテーマを開き、解説・出典・質問をまとめてコピーできます。'
        end='</section>';links=''
    else:
        start='<main class="wrap page"><div class="panel ai-page">';back='../index.html#all'
        note='ウェブを読めるAIに、テーマのURLを渡してください。関連する記事の本文と適用条件、出典を一度に参照できます。'
        end='</div></main>'
        links=f'''<p class="index-links"><a href="../llms.txt">テキスト版のテーマ索引</a>　<a href="../index.html#about">編集方針</a></p>'''
    how='''<div class="sample"><strong>質問の例</strong><p>このページを読んで、GHPの室内機の台数だけで判断すると見落とす条件を、出典と一緒に教えて。機種固有の条件も明記して。</p></div>''' if not port else ''
    return f'''{start}<a class="back" href="{back}">← 記事一覧</a><div class="kicker">{i('spark')} AI GUIDE</div><h1>技術手帳をAIと使う</h1><p>{note}</p>
{how}<p class="ai-note">URLを読めない場合はテーマを開き、「本文と質問をまとめてコピー」を使えます。参照できる範囲はAIの環境によります。回答は原典で確認してください。</p>
<div class="ai-find"><label class="search">{i('search')}<input id="topicFind" type="search" aria-label="テーマを検索" placeholder="テーマ、記事名、タグで検索" maxlength="100"></label><b id="aiCount" aria-live="polite">{len(groups)}テーマ</b></div>
<p id="aiNone" hidden>一致するテーマがありません。検索語を減らしてみてください。</p>
{''.join(directory)}{links}{end}'''
def tagpanel():
    quick=['公共工事','コンサル向け','情報技術']
    items=''.join(f'<button class="chip" data-tag="{esc(t)}" aria-pressed="false">#{esc(t)}<small>{tagcounts[t]}</small></button>' for t in taglist)
    choices=''.join(f'<button class="chip" data-tag="{esc(t)}" aria-pressed="false">#{esc(t)}</button>' for t in quick)
    return f'''<div class="tagrow"><button id="allTags" aria-expanded="false" aria-controls="tagpanel">{i('tag')}タグ一覧{i('down')}</button><div class="shortcut">{choices}</div></div>
<div class="tagpanel" hidden id="tagpanel"><div class="tagprompt"><span>複数選ぶと、すべてのタグが付いた記事を表示</span><button id="unselect">タグ解除</button></div>
<div class="chiplist">{items}</div><div class="finish"><select id="layer" aria-label="記事の形式"><option value="">すべての形式</option>{options(['技術解説','実務メモ'])}</select><button id="finishTags" class="bt primary">記事を見る</button></div></div>'''
def home(port):
 hero='<img class="illustration" src="equipment.svg" alt="配電盤と変圧器のイメージ図">' if not port else read('equipment.svg').replace('<svg ','<svg class="illustration" ',1)
 qs=''.join('<button type="button" data-key="'+s+'">'+s+'</button>' for s in ['受変電','GHP','電力量','MiB','漏電遮断器'])
 sidebar=''.join(f'<button class="trade" data-cat="{c}">{i("all" if c=="すべて" else c)}{"すべての分野" if c=="すべて" else c}<small>{sum(x["trade"]==c or c=="すべて" for x in data)}</small></button>' for c in trades)
 buttons=''.join(f'<button data-level-btn="{s}">{s}</button>' for s in ['すべて']+levels)
 aiurl='#ai' if port else 'ai/'
 directory=f'<section class="extra panel" id="themes" hidden><a class="back" href="#all">← 記事一覧</a><h1>テーマ別に読む</h1><p>同じテーマの記事をひとつのページで読めます。<a href="{aiurl}">AIと使うためのテーマ一覧 →</a></p>'
 for trade in trades[1:]:
    directory+='<h2>'+trade+'</h2><div class="theme-buttons">'
    for t in groups:
       if not any(x['trade']==trade for x in members(t)):continue
       label=esc(t)+'　'+str(len(members(t)))+'件'
       directory+=f'<a class="bt" href="#group-{topics[t]}">{label}</a>' if port else f'<a class="bt" href="t/{topics[t]}.html">{label}</a>'
    directory+='</div>'
 directory+='</section>'
 start=['w01','e01','u01','m03','e02','p05']
 ordered=sorted(data,key=lambda a:start.index(a['id']) if a['id'] in start else len(start))
 cards='\n'.join(card(x,port) for x in ordered)
 aihelp='本文と質問をまとめてコピー' if port else 'テーマのURLをAIに渡す'
 body=f'''<main><div id="catalog"><section class="hero"><div class="wrap">{hero}
<div class="kicker">ENGINEERING　/　FIELD NOTES</div>
<h1>技術者のための知識集</h1><p>基礎から仕様の細則まで、<wbr>具体例と原典をひとつに。</p>
<a class="ai-cta" href="{aiurl}">{i('spark')}{aihelp} <span>→</span></a>
<form class="lookup" role="search"><label class="search">{i("search")}<input type="search" id="q" placeholder="キーワード、タグ、記事番号で検索" aria-label="記事を検索" autocomplete="off" maxlength="120"><kbd>/</kbd></label>
<div class="keyword"><span>キーワード</span>{qs}</div></form></div></section>
<div class="wrap layout"><aside><h2 class="aside-title">{i("folder")}分野で探す</h2><div class="trades">{sidebar}</div>
<div class="sidefoot"><b>資料の読み方</b>原典の版や対象機種、採用されている仕様を確認してください。<p style="margin-top:10px"><a href="#sources">参照資料を見る →</a></p></div></aside>
<section id="list"><div class="bar"><div class="hflex"><h2 id="title">記事一覧</h2><span class="count" id="count" aria-live="polite">{len(data)} 件</span></div>
<div class="filters"><select id="trade-m" aria-label="分野">{options(trades)}</select><select id="phase" aria-label="工程"><option value="">全工程</option>{options(['設計','積算','施工','検査'])}</select><select id="org" aria-label="出典"><option value="">全出典</option>{options(['国交省','東京都','経産省','メーカー','電力会社','規格・技術資料'])}</select><button class="bt printer" id="print" title="表示中の全記事を印刷" aria-label="印刷">{i("print")}<span class="mobileHide">印刷</span></button></div></div>
<div class="tabs">{buttons}<button class="reset" id="clear" hidden>条件を解除</button></div>
{tagpanel()}
<div id="tools" class="tools" hidden><button class="bt primary" id="combine">本文と質問をまとめてコピー</button></div>
<div class="empty" hidden><b id="emptyTitle"></b><p id="emptyBody"></p><button class="bt reset">全記事に戻る</button></div>
<div class="entries">{cards}</div><div class="up"><a href="#all">記事一覧の先頭へ ↑</a></div></section></div></div>
{sources()}{directory}{about}{ai_page(True) if port else ''}</main>'''
 return htmlpage(body,port=port,index=True)
def article(x):
 g=x['group'];related=[y for y in data if y['group']==g and x!=y][:4]
 relatedhtml=''.join(f'<a href="{y["id"]}.html">{esc(y["title"])} →</a>' for y in related)
 body=f'''<main class="wrap page"><article class="panel record"><div class="meta"><a class="back" href="../index.html#{x['id']}">← 記事一覧　/　{x['trade']}</a>{pin(x)}</div>
{tag(x)}<h1 class="topic">{esc(x['title'])}</h1>
{inner(x,True)}<div class="related"><h2>{esc(g)}の関連記事</h2>{relatedhtml}<a href="../t/{topics[g]}.html">このテーマをまとめて読む →</a></div>
<p class="legal">技術手帳　／　2026.12.26　資料の読み方は <a href="../index.html#about">サイト案内</a> をご覧ください。</p></article></main>'''
 return htmlpage(body,title=x['title'],prefix='../')
def topic(g):
 group=[x for x in data if x['group']==g]
 docs=''.join(f'<article class="record">{tag(x)}<h2 class="topic"><a href="../n/{x["id"]}.html">{esc(x["title"])}</a></h2>{inner(x,True)}</article>' for x in group)
 body=f'''<main class="wrap page"><div class="panel collection"><a class="back" href="../index.html#themes">← テーマ別一覧</a><h1>{esc(g)}　{len(group)}件</h1><p>このテーマの解説、条件、出典をまとめました。ウェブを読めるAIにこのページのURLを渡して質問できます。</p>{sharebar("",g)}<div class="tools"><button class="bt" id="topicCopy">{i("copy")}本文と質問をまとめてコピー</button><a href="../ai/">AIと使う方法 →</a></div>{docs}</div></main>'''
 return htmlpage(body,title=g,prefix='../')
for f in (out/'t').glob('*.html'):
 if f.stem not in topics.values():raise ValueError(f'旧テーマページを確認してください {f}')
for f in (out/'n').glob('*.html'):
 if f.stem not in [x['id'] for x in data]:raise ValueError(f'旧記事ページを確認してください {f}')
for name in ['style.css','app.js','equipment.svg']:shutil.copyfile(root/name,out/name)
for name in ['n','t','ai']:(out/name).mkdir(exist_ok=True)
write(out/'.nojekyll','')
write(out/'index.html',home(False))
write(out/'ai'/'index.html',htmlpage(ai_page(),title='AIと使う',prefix='../',ai=True))
lines=['# 技術手帳','','> 技術の基礎や仕様の細則を具体例と出典で解説する非公式の個人サイト。','', 'テーマのページに記事の全文と参照資料があります。法令・契約条件・製品例は適用範囲が異なります。','', '## テーマ別の本文と出典','']
for g in groups:
    lines.append(f'- [{g}]({site}t/{topics[g]}.html) — '+ ' ／ '.join(x['title'] for x in members(g)))
lines+=['','## 案内','',f'- [AIと使う]({site}ai/)',f'- [技術手帳]({site})']
write(out/'llms.txt','\n'.join(lines)+'\n')
for x in data:write(out/'n'/(x['id']+'.html'),article(x))
for g in groups:write(out/'t'/(topics[g]+'.html'),topic(g))
write(root/'GijutsuTecho.html',home(True))
print('Articles:',len(data),'Topics:',len(groups))
