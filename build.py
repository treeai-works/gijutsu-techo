from pathlib import Path
from distribution import download_bar, publish
import json,html,re,collections,shutil
root=Path(__file__).parent.resolve()
out=root/'docs'
out.mkdir(exist_ok=True)
def read(name):return (root/name).read_text(encoding='utf-8')
def write(path,s):path.write_text(s,encoding='utf-8')
def esc(t):return html.escape(t,quote=True)
base=json.loads(read('articles.json'))
fire_additions=json.loads(read('fire.json'))
cases=json.loads(read('cases.json'))
specs=json.loads(read('specs.json'))
electric=[x for book in ('design','power','devices','comms') for x in json.loads(read('electric-'+book+'.json'))]
assert all(x['body'].count('\n')==1 and x['ask'] and x['refs'] and x['kind'] in ('標準仕様','積算基準','技術基準の解釈') for x in electric)
switching=json.loads(read('electric-switching.json'))
switch_ids={x['id'] for x in switching}
assert all(re.fullmatch(r'sw[0-9]{3}',x['id']) and x['body'].count('\n')==2 and x['ask'] and
           x['kind'] in ('法令','契約条件','メーカー例','実務メモ') for x in switching)
electric.extend(switching)
renovation=[x for book in ('existing','calculation','systems','conditions') for x in json.loads(read('renovation-'+book+'.json'))]
assert all(x['body'].count('\n')==1 and x['ask'] and 'コンサル向け' in x['tags'] for x in renovation)
data=base+fire_additions+cases+specs+electric+renovation
specs=specs+[x for x in electric if x['kind']=='標準仕様']
assert all(x['body'].count('\n')==1 and x['kind'] in ('工事監査事例','会計検査事例','事故事例') for x in cases)
assert len({x['title'] for x in data})==len(data)
assert all(x['kind']=='消防審査基準' and '東京消防庁' in x['tags'] for x in fire_additions)
assert all(x['phase'] in ('設計','積算','施工','検査','保全') for x in data)
assert len(set(x['id'] for x in data))==len(data)
assert all(re.fullmatch('(?:[a-z]|pe|pm|ne|nm|na|nr|nq|zi|ra|ca|mx|sc|dc|co|ff|pg|sw)[0-9]+',x['id']) and all(u.startswith('https://') for l,u in x['refs']) for x in data)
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
priority=['既存遡及','既設流用','設計計算','工事区分','消防通知','許容電流','設計変更','電力協議','学校施設','電気設備工事','数量積算','電技解釈','標準仕様書','告示','方針指針','工種間調整','工事監査','会計検査','事故事例','東京消防庁','行政指導','建築設備設計基準','受変電設備','停復電','空調設備','配線配管','構内電路','公共工事','コンサル向け','施工者向け','保全向け','情報技術']
tagcounts=collections.Counter(t for x in data for t in x['tags'])
taglist=priority+[k for k,c in tagcounts.most_common() if k not in priority]
assert all(x['trade'] in trades[1:] and x['level'] in levels and x['refs'] and x['tags'] and len(set(x['tags']))==len(x['tags']) for x in data)
assert all(re.fullmatch(r'[ぁ-んァ-ヶー・一-龥々a-zA-Z0-9]+',t) for t in taglist)
def origin(url):
    host=url.split('/')[2]
    sources={'www.mhlw.go.jp':'厚生労働省','www.hamaden.or.jp':'横浜市電設協会',
             'jeea.or.jp':'日本電気技術者協会','www.hiroshima-denki.com':'中国電気保安協会',
             'www.daihen.co.jp':'メーカー','san-eisha.co.jp':'メーカー','www.mitsubishielectric.co.jp':'メーカー',
             'www.kansa.metro.tokyo.lg.jp':'東京都監査委員','report.jbaudit.go.jp':'会計検査院',
             'www.city.kobe.lg.jp':'神戸市','www.city.nagano.nagano.jp':'長野市','www.city.ebina.kanagawa.jp':'海老名市',
             'www.city.funabashi.lg.jp':'船橋市','anzeninfo.mhlw.go.jp':'厚生労働省','www.ktr.mlit.go.jp':'関東地方整備局'}
    if host in ('www.swcc.co.jp','www.kitaniti-td.co.jp','www.fujikura-dia.co.jp','dl.mitsubishielectric.co.jp','fa-faq.mitsubishielectric.co.jp'):return 'メーカー'
    if host=='www.jcma2.jp':return '日本電線工業会'
    if host=='www.maff.go.jp':return '農水省'
    if host in sources:return sources[host]
    if host.startswith('www.safety-') and host.endswith('.meti.go.jp'):return '産業保安監督部'
    if host=='www.tfd.metro.tokyo.lg.jp':return '東京消防庁'
    if host.endswith('.metro.tokyo.lg.jp'):return '東京都'
    if host=='www.env.go.jp':return '環境省'
    if host=='www.fdma.go.jp':return '消防庁'
    if host=='www.mext.go.jp':return '文科省'
    if host=='laws.e-gov.go.jp':return 'e-Gov'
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
    description=(esc(title)+'。' if title else '')+'技術手帳は電気や建築、設備、情報技術の基礎と実務を解説する個人サイト。オフラインでも使える全文テキストを配布しています。'
    alternate='' if port else f'<link rel="alternate" type="text/plain" href="{prefix}llms-full.txt" title="技術手帳の全記事">' if (index or ai) else ''
    style='<style>'+css+'</style>' if port else f'<link href="{prefix}style.css?v=011" rel="stylesheet">'
    script='<script>'+js+'</script>' if port else f'<script src="{prefix}app.js?v=011"></script>'
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><meta name="theme-color" content="#09383c"><meta name="description" content="{description}">
<title>{fulltitle}</title>{alternate}{style}</head>
<body data-build="{'offline' if port else 'pages'}">{nav}
{content}
<footer><div class="wrap"><span>技術手帳　／　非公式の個人制作資料・試作版<br>公開資料を基に生成AIで作成。適用条件は原典や個別の仕様でご確認ください。</span><span><span lang="en">TreeAI Works</span><br>編集日　2026.12.27</span></div></footer>
<button type="button" class="toplink" hidden aria-label="先頭に戻る">{i('down')}</button>
<div role="status" id="toast" hidden></div><dialog><b>AIに渡す内容・参照情報</b><p>自動コピーが使えないため、下の文章を選択してコピーしてください。</p><textarea aria-label="コピーする内容" readonly></textarea><button class="bt">閉じる</button></dialog>
{script}</body></html>'''
def tag(x):
 k=x['kind']
 org='東京都' if '東京都' in x['refs'][0][0] else '国交省' if '国土交通省' in x['refs'][0][0] else ''
 if any('国土交通省' in l for l,u in x['refs']) and any('東京都' in l for l,u in x['refs']): org='国・都'
 sty='base' if k=='基礎解説' else 'p' if k=='メーカー例' else 'i' if k=='実務メモ' else 'r' if not org else 'n' if org=='国交省' else ''
 if k in case_codes:sty=case_codes[k]
 tp='計算例' if k=='基礎解説' else (org+'・' if k=='標準仕様' else '')+k
 return f'<div class="tags"><span class="type {sty}">{esc(tp)}</span><span class="lv">{esc(x["level"])}</span><span class="cat">{esc(x["group"])}</span><span>{esc(x["phase"])}</span><span class="code">{x["id"].upper()}</span></div>'
def pin(x):return f'<button type="button" class="pin" aria-label="しおり" data-id="{x["id"]}">{i("pin")}</button>'
def inner(x,stand=False,port=False):
    r=x['refs'];title=x['title'];ident=x['id']
    tokyo=any('www.zaimu.metro.tokyo.lg.jp/' in u for l,u in r)
    ref=''.join(anchor(u,l) for l,u in r)
    caveat={
      '契約条件':'契約で採用した版・特記と工事範囲を確認してください。',
      '工事監査事例':'当時の自治体の監査結果・措置を紹介しています。個別の指摘や意見を一律の義務とせず、今回の約款、適用規程、特記で確認してください。',
      '会計検査事例':'会計検査院の個別事例です。工事費と補助対象額・国庫補助金を区別し、今回の設計条件や交付要件を原典で確認してください。',
      '事故事例':'公表資料には原因の推定も含まれます。下記の出典と現場条件を照合し、作業可否は現場の責任者・専門担当者が安全を確認した上で判断してください。',
      '消防審査基準':'東京消防庁管内の審査基準です。◆印の行政指導、法令上の要求、個別の協議事項を区別し、管轄と適用時点を確認してください。図面の照合方法や質問は実務例です。',
      '設計基準':'国土交通省『建築設備設計基準』令和9年版の公開本文と照合例です。主な想定は延べ面積がおおむね1万㎡以下の一般的な事務庁舎。対象施設・採用版・特記を確認してください。',
      '東京都指針':'東京都の公開資料を基にしています。年度・対象工事と特記を確認し、調達条件、方針上の目標、手引きの例示を区別してください。',
      '国の指針':'国の公表資料と照合例です。制度の適用要件、施設ごとの目標、導入事例で採用した方法を区別してください。',
      '告示':'告示に基づく解説です。対象設備と適用時点を先に確認し、改正前の資料は改正告示と併読してください。図面の照合方法は実務例です。',
      '告示・技術的助言':'告示と国の技術的助言を参照しています。助言の例示や推奨と、法令の要求事項を区別してください。',
      '現況調査':'国の現況調査の手順を扱います。調査範囲と不足資料を建築士等と整理し、個別の緩和要件を別途確認してください。',
      '通知・質疑':'消防庁の通知・質疑回答が前提にした設備、規模、工事内容を照合し、所轄の取扱いを確認してください。',
      '改修仕様':'国の改修仕様書を採用した場合の例です。特記と工事範囲を優先し、安全措置は別途計画してください。',
      '設計計算':'条件を仮定した照合例です。計算式の前提、系統条件、適用基準、製品の保証値を確認してください。個別の機器が使えるかはこの例だけでは決まりません。',
      '工事区分':'標準図・仕様書は採用版と該当箇所を確認してください。作業の分担は契約図書と機器の納入範囲で定めます。',
      '技術資料':'メーカー資料の掲載例です。低圧用JCS 0168-2は2026年に改正されました。内線規程・改正版との数値の一致は未確認です。採用版、現品の仕様と布設条件を照合してください。',
      '設計指針':'文部科学省の学校施設整備指針を参照した設計例です。指針の推奨事項と法令・発注仕様の要求を区別してください。',
      '供給条件':'東京電力パワーグリッドの例です。供給区域、契約、申込先、適用する約款と実施日を確認してください。',
      '積算・変更':'国の営繕工事の資料を基にしています。発注者、契約方式、適用する約款・特記と手続を確認してください。',
      '法令':'法令の対象と例外を示しています。適用日の条文と、関連する告示・地域の条例等を確認してください。図面の照合方法は実務例です。',
      '基礎解説':'数値は考え方を示す例です。機器や資料で使っている単位と測定条件を確認してください。','標準仕様':'標準仕様の解説です。採用された発注者・版・特記と適用範囲を確認してください。','実務メモ':'実務上の照合例です。参照資料に関連する確認方法を示しています。','メーカー例':'掲載機種に関する例です。採用機種の説明書で再確認してください。','積算基準':'国の数量積算基準を用いた照合例です。適用する積算基準と単価の包含範囲を確認し、計測の対象外と施工の省略を区別してください。','技術基準の解釈':'省令の技術的要件を満たす方法を示した解釈の一例です。適用時点の改正を確認してください。'}[x['kind']]
    if x['group'] in ('学校の空調と換気','教室騒音と設備更新'):
        caveat='学校環境衛生基準の解説です。望ましいとされた水準、検査の条件、契約で指定された竣工試験を区別してください。'
    paras=''.join('<p>'+esc(p)+'</p>' for p in x['body'].split('\n'))
    if x['kind'] in case_codes:
        fact,point=x['body'].split('\n')
        paras=f'<b class="case-head">{case_header(x)}</b><p>{esc(fact)}</p><b class="case-head">技術手帳の確認例</b><p>{esc(point)}</p>'
    if ident in renov_ids:
        lead,check=x['body'].split('\n')
        label={'設計計算':'計算の前提','工事区分':'仕様・図面での前提','通知・質疑':'消防庁の取扱い','技術資料':'掲載資料の条件','設計指針':'施設整備指針の考え方','積算・変更':'国の営繕資料の扱い','供給条件':'東京電力パワーグリッドの例'}.get(x['kind'],'根拠と適用範囲')
        paras=f'<b class="case-head">{label}</b><p>{esc(lead)}</p><b class="case-head">設計での照合例</b><p>{esc(check)}</p>'
    if ident in switch_ids:
        caveat='計画停電の検討用です。現場の操作票には使えません。保安規程、実際の結線、機器の取扱説明書と照合し、保安担当者と作業指揮者が手順を確認してください。'
    elif ident in electric_ids and ident not in spec_ids:
        lead,check=x['body'].split('\n')
        caption='国交省　公共建築設備数量積算基準・令和7年改定' if x['kind']=='積算基準' else '経済産業省　電気設備の技術基準の解釈'
        paras=f'<b class="case-head">{caption}</b><p>{esc(lead)}</p><b class="case-head">設計での照合例</b><p>{esc(check)}</p>'
    if ident in spec_ids:
        lead,check=x['body'].split('\n')
        book=spec_books[ident[:2]]
        paras=f'<b class="case-head">{book[0]}　{book[2]}</b><p>{esc(lead)}</p><b class="case-head">照合のポイント</b><p>{esc(check)}</p>'
        caveat='契約で採用された仕様書・版・特記を確認してください。照合方法は実務例を含みます。'
        if ident.startswith('nr'):caveat+=' 改修仕様書が通常の工事の標準仕様書を引用する項目では、引用された範囲も確認してください。'
        elif ident.startswith('n'):caveat+=' 国の改修工事標準仕様書を使う場合は、適用条項と参照先を別に確認してください。'
    if ident in ('r10','t01'):
        paras+="""
<table class="amp-table">
<caption>東京消防庁　共用変圧器の照合例<br> I ＝ 対象の変圧器の二次定格電流</caption>
<thead><tr><th scope="col">結線</th><th scope="col">個別の条件</th><th scope="col">合計の条件</th></tr></thead>
<tbody><tr><th scope="row">第3－4図<br>個別分岐</th><td>各AT ≦ I<br>直近上位の標準定格に例外あり</td><td>一般・消防用の直下のAT合計 ≦ 2.14 I</td></tr>
<tr><th scope="row">第3－5図<br>一般主幹の一次側で分岐</th><td>一般主幹のAT ≦ 1.5 I</td><td>一般主幹と消防用のAT合計 ≦ 2.14 I</td></tr></tbody></table>
<p class="amp-note">合計には設置済みの将来用も含みます。第3－4図の合計に限り、過負荷を検出して一般負荷回路を遮断する装置があれば例外があります。第3－5図は一般主幹の下流を二重に加算しません。両図とも遮断容量と保護協調は別に確認します。</p>"""
    if not stand:
        more=f'<a href="n/{ident}.html">{i("go")}個別ページを開く</a>' if not port else f'<a href="#{ident}">{i("link")}この記事を表示</a>'
        if not port:more+=f'<a href="t/{topics[x["group"]]}.html">同じテーマをまとめて読む</a>'
    else:more=f'<button class="printer">{i("print")}印刷</button>'
    if not port:more+=f'<button class="copyUrl" data-href="{"../" if stand else ""}n/{ident}.html">{i("link")}記事URLをコピー</button>'
    if not port and '告示' in x['tags']:
        more+=f'<a href="{"../" if stand else ""}notices/#{areas[main_area(x)]}">告示索引へ →</a>'
    if not port:
        prefix='../' if stand else ''
        shelf=next((slug for slug,label,kind,name,desc in shelves if kind==x['kind']),None)
        if x['kind'] in case_codes:
            more+=f'<a href="{prefix}cases/#theme-{topics[x["group"]]}">監査と事故の索引へ →</a>'
            for topic_id in case_topics.get(ident,'').split():
                more+=f'<a href="{prefix}t/{topic_id}.html">関連解説　{esc(by_id[topic_id]["group"])} →</a>'
        if ident in renov_ids:
            more+=f'<a href="{prefix}renovation/#theme-{topics[x["group"]]}">改修設計の手引きへ →</a>'
            if ident.startswith('ca'):more+=f'<a href="{prefix}ampacity/">ケーブルの許容電流表を探す →</a>'
        if ident in switch_ids:
            more+=f'<a href="{prefix}review/?work=el-switching">停電・復電のチェック表 →</a>'
        if ident in electric_ids:
            more+=f'<a href="{prefix}electric/#theme-{topics[x["group"]]}">電気設備工事の設計と積算へ →</a>'
        if ident in spec_ids:
            more+=f'<a href="{prefix}specs/#theme-{topics[x["group"]]}">標準仕様書の索引へ →</a>'
        for k in spec_pairs[ident]:
            target=by_id[k]
            more+=f'<a href="{prefix}n/{k}.html">併読　{esc(target["group"].split("｜")[0])}　{esc(target["title"])} →</a>'
        if ident in air_associations:
            point=air_associations[ident]
            more+=f'<a href="{prefix}ghp/{point[0].lower()}/#{point}">GHPの設計照合　{point}　{esc(air_rows[point]["title"])} →</a>'
        if ident in fire_links:more+=f'<a href="{prefix}fire/#{fire_links[ident]}">消防審査の索引へ →</a>'
        if shelf:more+=f'<a href="{prefix}guides/#{shelf}">方針・指針の索引へ →</a>'
        if ident=='r10':more+=f'<a href="{prefix}t/t01.html">共用変圧器の1.5倍・2.14倍と計算例 →</a>'
        if ident in ('t01','t02','t03','t04','t05'):more+=f'<a href="{prefix}n/r10.html">専用型と共用型の違い →</a>'
        if ident in ('t01','r10'):more+=f'<a href="{prefix}review/?work=fire">非常電源の確認リスト →</a>'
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
def sources(port):
 links=[
 ('東京都財務局｜東京都標準仕様書・標準図の配布ページ','https://www.zaimu.metro.tokyo.lg.jp/ja/kenchiku/eizen/siyousho_enasi'),
 ('東京都電気設備工事標準仕様書 令和8年版','https://www.zaimu.metro.tokyo.lg.jp/documents/d/zaimu/r8-tmg-elec-standard-spec-pdf'),
 ('東京都機械設備工事標準仕様書 令和8年版','https://www.zaimu.metro.tokyo.lg.jp/documents/d/zaimu/r8-tmg-mech-standard-spec'),
 ('国土交通省｜公共建築設備数量積算基準 令和7年改定','https://www.mlit.go.jp/common/001178207.pdf'),
 ('国土交通省｜公共建築工事標準仕様書（電気設備工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888825.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（電気設備工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888847.pdf'),
 ('国土交通省｜公共建築工事標準仕様書（機械設備工事編）令和7年版・修補版','https://www.mlit.go.jp/gobuild/content/001967513.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（機械設備工事編）令和7年版・修補版','https://www.mlit.go.jp/gobuild/content/001967517.pdf'),
 ('国土交通省｜公共建築工事標準仕様書（建築工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888816.pdf'),
 ('国土交通省｜公共建築改修工事標準仕様書（建築工事編）令和7年版','https://www.mlit.go.jp/gobuild/content/001888823.pdf'),
 ('経済産業省｜電気事業法 告示・内規等（電気設備の技術基準の解釈）','https://www.meti.go.jp/policy/safety_security/industrial_safety/law/denjikokuji.html')]
 for x in data:
    if x['id'] in renov_ids or x['kind'] in ('設計基準','東京都指針','国の指針','消防審査基準','メーカー例','基礎解説','告示','法令','告示・技術的助言','技術基準の解釈'):
        for title,url in x['refs']:
            if not any(url.split('#')[0]==j.split('#')[0] for a,j in links):
                links.append((title.split(' 電源')[0],url))
 nurl='#tag-告示' if port else 'notices/'
 return '<section class="extra panel" id="sources" hidden><a class="back" href="#all">← 記事一覧</a><h1>資料一覧</h1><p>各記事に判断の根拠となる資料と該当箇所を掲載しています。PDFのページ指定が効かない場合は、条番号や表番号で検索してください。都の仕様書に関する解説は東京都財務局出典です。</p><p><a href="'+nurl+'">告示の関連記事を探す →</a>　<a href="'+('#tag-事故事例' if port else 'cases/')+'">監査・事故の公表資料は各事例へ →</a></p><ul>'+''.join('<li>'+anchor(u,l)+'</li>' for l,u in links)+'</ul></section>'
groups=list(dict.fromkeys(x['group'] for x in data))
topics={g:next(x['id'] for x in data if x['group']==g) for g in groups}
about='''<section id="about" class="extra panel" hidden><a class="back" href="#all">← 記事一覧</a><h1>技術手帳について</h1>
<p>図面やカタログを読んでいて「この場合も同じでいいの？」と迷ったときに、判断の根拠を探せる技術者のための個人サイトです。電気・建築・設備を中心に、情報技術の単位や分野をまたぐ基礎知識も扱います。</p>
<h2>自分に合う記事を探す</h2><p>「基礎」は用語や数字の読み方、「実務」は設計や現場での照合例、「細則」は仕様の例外や機種別の条件を中心に扱います。タブは読みたい内容の目安です。</p>
<p>空白で区切ると、すべての語を含む記事を表示します。「サーモシール」などの通称や「#電源 GHP」のような検索も使えます。複数のタグを選ぶと、すべてに当てはまる記事が残ります。記事中のタグを開くとそのタグだけで探し直せます。</p>
<h2>タグと適用条件</h2><p>「コンサル向け」には設計・積算・工事監理の確認点も含みます。「公共工事」は公共の仕様や発注条件が主題の記事です。タグは探すための目印です。タグの有無だけで個別の工事への適用は決まりません。</p>
<p>国や自治体の標準仕様書は、採用の有無、版、特記、対象範囲を確認してください。民間の案件にも同じ条件が当てはまるとは限りません。メーカー例は対象製品に限って読み、法令、技術基準の解釈、契約仕様、実務上の提案を区別してください。</p>
<h2>監査・事故事例の読み方</h2>
<p>自治体の監査、会計検査院の検査報告、関係機関の事故資料から論点を選び、事例と当サイトの確認例を分けて紹介しています。件数は記事数です。発生頻度や違反の多さを示す統計ではありません。過去の積算・契約条件や事故の対策例を現在の一律の義務として扱わないでください。</p>
<h2>編集と情報の取り扱い</h2><p>公開資料を基に生成AIで編集した非公式の試作版です。専門家による全記事の査読は未実施です。数値や条件は原典を参照し、安全に関する判断は有資格者や設備の管理者と行ってください。</p>
<p>サイトからAIへの自動送信や資料のアップロードは行いません。しおりは記事番号だけをブラウザに保存し、検索はページ内で行います。保存できない場合、しおりは画面を閉じると消えます。アクセス解析・広告はありません。配信元やリンク先のアクセス記録は各サービスの方針によります。業務で使うときは所属先の規程を確認し、非公開情報や個人情報は入力しないでください。</p>
<p class="legal">技術手帳　試作版 0.10　／　編集日 2026年12月27日</p></section>'''
def members(group):return [x for x in data if x['group']==group]
def sharebar(href,subject):
    return f'''<div class="sharebar"><button class="bt primary copyUrl" data-href="{href}">{i('link')}AIに渡すURLをコピー</button><button class="bt copyQuestion" data-href="{href}" data-subject="{esc(subject)}">{i('ask')}URLと質問をコピー</button></div>'''
# The first subject tag determines the single listing in the gazette index.
areas={'受変電設備':'power','空調設備':'air','配線配管':'wiring','構内電路':'site'}
notice_pattern=re.compile(r'(?:平成|昭和|令和)\d+年[一-龥・]+告示第\d+号')
notices=[x for x in data if '告示' in x['tags']]
def notice_numbers(x):
    return list(dict.fromkeys(s for label,url in x['refs'] for s in notice_pattern.findall(label)))
def main_area(x):
    return next(t for t in x['tags'] if t in areas)
assert all(notice_numbers(x) and main_area(x) for x in notices)
def reference_labels(x):
    return ' '.join(l for l,u in x['refs'])
def notice_page():
    numbers=set(s for x in notices for s in notice_numbers(x))
    nav=[];sections=[]
    for name,slug in areas.items():
        rows=[x for x in notices if main_area(x)==name]
        nav.append(f'<a href="#{slug}">{name}<b>{len(rows)}</b></a>')
        blocks=[]
        for g in dict.fromkeys(x['group'] for x in rows):
            articles=[x for x in rows if x['group']==g]
            numbers_in_group=list(dict.fromkeys(n for x in articles for n in notice_numbers(x)))
            labels=''.join(f'<span>{esc(n)}</span>' for n in numbers_in_group)
            index=[]
            for x in articles:
                terms=' '.join(x['tags']+[x['id'],name,g,x['phase'],reference_labels(x)])
                index.append(f'<li data-terms="{esc(terms)}"><a href="../n/{x["id"]}.html"><small>{x["id"].upper()}</small><span>{esc(x["title"])}</span></a></li>')
            blocks.append(f'''<section class="notice-group"><h3>{esc(g)}</h3><div class="notice-refs">{labels}</div>
<ul>{''.join(index)}</ul><a class="whole" href="../t/{topics[g]}.html">このテーマをまとめて読む →</a></section>''')
        sections.append(f'''<section class="notice-area" id="{slug}"><div class="area-title"><h2>{name}</h2>
<a href="../index.html#tag-{name}">この分野の全記事 →</a></div>{''.join(blocks)}<a class="whole" href="#lookup">索引の先頭へ ↑</a></section>''')
    content=f'''<main class="wrap page"><div class="panel notice-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">REFERENCE　/　告示</div>
<h1>告示から探す</h1><p>制定・改正を含む{len(numbers)}件の告示を、{len(notices)}本の記事から引けます。「建告1422」「昭50消告7」などの略記や設備名で絞り、記事の「原典・参照箇所」から公表資料を開けます。</p>
<div class="ai-find"><label class="search">{i('search')}<input id="noticeFind" type="search" aria-label="告示を検索" placeholder="例　建告1422、消防庁、GHP" maxlength="100"></label><b id="noticeCount" aria-live="polite">{len(notices)} 件</b></div>
<div class="notice-nav">{''.join(nav)}</div>
<p class="notice-tip">記事は主な分野に一度ずつ掲載しています。改正前の資料には改正告示も併記しています。適用日、経過措置や地域の指定は工事ごとにご確認ください。</p>
<p id="noticeNone" hidden>該当する記事がありません。号数だけで検索するか、検索語を減らしてください。</p>
{''.join(sections)}</div></main>'''
    return htmlpage(content,title='告示索引　受変電・空調・配線配管・構内電路',prefix='../')


def air_entry(prefix='',port=False):
    if port:return ''
    return f'<div class="designentry"><a class="airentry" href="{prefix}renovation/"><span>改修設計　{len(renovation)}記事</span>既存遡及・既設流用 →</a><a class="airentry" href="{prefix}ampacity/"><span>電線・ケーブル</span>許容電流表を探す →</a><a class="airentry" href="{prefix}electric/"><span>{len(electric_heads)}テーマ・{len(electric)}記事</span>電気設備工事 →</a><a class="airentry" href="{prefix}ghp/"><span>設計照合　全110件</span>GHP空調更新 →</a></div>' 
def ai_page(port=False):
    # All destinations and their subjects are in the initial document, without client-side routing.
    directory=[]
    pinned=['共用変圧器と遮断器','受変電の構成と監視','単位の読み方','電力の基礎','GHPの電源','受変電']
    for g in list(dict.fromkeys([v for v in pinned if v in groups]+groups)):
        records=members(g);code=topics[g];trade='・'.join(dict.fromkeys(x['trade'] for x in records))
        path='#group-'+code if port else '../t/'+code+'.html'
        titles=''.join('<li>'+esc(x['title'])+'</li>' for x in records)
        extras=' '.join(dict.fromkeys(t for x in records for t in x['tags']+[x['level'],x['id'],reference_labels(x)]))
        btns='' if port else sharebar(path,g)
        directory.append(f'''<section class="ai-entry" data-terms="{esc(extras)}"><small>{trade}　/　{len(records)}件</small>
<h2><a href="{path}">{esc(g)} {i('go')}</a></h2><ul>{titles}</ul>{btns}</section>''')
    if port:
        start='<section class="extra panel" id="ai" hidden>';back='#all'
        note='単体版では、下の一覧からテーマを開き、解説・出典・質問をまとめてコピーできます。'
        end='</section>';links=''
    else:
        start='<main class="wrap page"><div class="panel ai-page">';back='../index.html#all'
        note='全記事をまとめて渡すには、「全文を保存」からテキストをダウンロードして添付します。テーマを絞る場合は、一覧から本文を開いてURLや内容をコピーできます。'
        end='</div></main>'
        links=f'''<p class="index-links"><a href="../review/">工事別チェック</a>　<a href="../guides/">方針・指針</a>　<a href="../llms.txt">テキスト版のテーマ索引</a>　<a href="../index.html#about">編集方針</a></p>'''
    how='''<div class="sample"><strong>質問の例</strong><p>このページを読んで、GHPの室内機の台数だけで判断すると見落とす条件を、出典と一緒に教えて。機種固有の条件も明記して。</p></div>''' if not port else ''
    return f'''{start}<a class="back" href="{back}">← 記事一覧</a><div class="kicker">{i('spark')} AI GUIDE</div><h1>技術手帳をAIと使う</h1><p>{note}</p>
{download_bar('../') if not port else ''}{air_entry('../',port)}{how}<p><a href="{"#tag-標準仕様書" if port else "../specs/"}">標準仕様書を探す →</a>　<a href="{"#tag-告示" if port else "../notices/"}">告示の関連記事を探す →</a>　<a href="{"#tag-方針指針" if port else "../guides/"}">方針・指針を探す →</a>　<a href="{"#tag-東京消防庁" if port else "../fire/"}">消防審査の索引 →</a>　<a href="{"#tag-工事監査" if port else "../cases/"}">監査と事故から学ぶ →</a></p><p class="ai-note">URLを読めない場合はテーマを開き、「本文と質問をまとめてコピー」を使えます。参照できる範囲はAIの環境によります。回答は原典で確認してください。</p>
<div class="ai-find"><label class="search">{i('search')}<input id="topicFind" type="search" aria-label="テーマを検索" placeholder="テーマ、告示番号、タグで検索" maxlength="100"></label><b id="aiCount" aria-live="polite">{len(groups)}テーマ</b></div>
<p id="aiNone" hidden>一致するテーマがありません。検索語を減らしてみてください。</p>
{''.join(directory)}{links}{end}'''
def tagpanel():
    quick=['告示','公共工事','コンサル向け','情報技術']
    items=''.join(f'<button class="chip" data-tag="{esc(t)}" aria-pressed="false">#{esc(t)}<small>{tagcounts[t]}</small></button>' for t in taglist)
    choices=''.join(f'<button class="chip" data-tag="{esc(t)}" aria-pressed="false">#{esc(t)}</button>' for t in quick)
    return f'''<div class="tagrow"><button id="allTags" aria-expanded="false" aria-controls="tagpanel">{i('tag')}タグ一覧{i('down')}</button><div class="shortcut">{choices}</div></div>
<div class="tagpanel" hidden id="tagpanel"><div class="tagprompt"><span>複数選ぶと、すべてのタグが付いた記事を表示</span><button id="unselect">タグ解除</button></div>
<div class="chiplist">{items}</div><div class="finish"><select id="layer" aria-label="記事の形式"><option value="">すべての形式</option>{options(['技術解説','実務メモ'])}</select><button id="finishTags" class="bt primary">記事を見る</button></div></div>'''
def home(port):
 hero='<img class="illustration" src="equipment.svg" alt="配電盤と変圧器のイメージ図">' if not port else read('equipment.svg').replace('<svg ','<svg class="illustration" ',1)
 qs=''.join(f'<a href="#tag-{name}">{name}</a>' for name in areas)
 noticeurl='#tag-告示' if port else 'notices/'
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
 start=['ca401','sw501','ra414','dc401','ff417','mx405','pg414','ra409','sc402','co401','ca405','ra417','nq206','pe302','ne208','nr208','zi201','pe203','pe331','ne215','nr220','nq210','pm101','pe123','nm142','ne134','na114','pm146','pe116','nm138','ne144','na101','q101','x201','q106','x116','q201','x106','q210','x301','a103','t101','r10','t01','c103','v125','t127','c107','v138','a110','g01','b06','y01','g14','h01','f04','z09','e01','w01','j11','z07','v01','u01','m03','e02','p05']
 ordered=sorted(data,key=lambda a:start.index(a['id']) if a['id'] in start else len(start))
 cards='\n'.join(card(x,port) for x in ordered)
 aihelp='本文と質問をまとめてコピー' if port else 'AIに渡す方法と全文保存'
 resources='' if port else '<div class="wrap resources"><a href="specs/">標準仕様書</a><a href="review/">工事別チェック</a><a href="cases/">監査と事故</a><a href="fire/">消防基準</a><a href="guides/">方針・指針</a><a href="guides/#changes">改定履歴</a></div>'
 body=f'''<main><div id="catalog"><section class="hero"><div class="wrap">{hero}
<div class="kicker">ENGINEERING　/　FIELD NOTES</div>
<h1>技術者のための知識集</h1><p>基礎から仕様の細則まで、<wbr>具体例と原典をひとつに。</p>
<a class="ai-cta" href="{aiurl}">{i('spark')}{aihelp} <span>→</span></a>
<form class="lookup" role="search"><label class="search">{i("search")}<input type="search" id="q" placeholder="キーワード、タグ、記事番号で検索" aria-label="記事を検索" autocomplete="off" maxlength="120"><kbd>/</kbd></label>
<div class="keyword browse"><a class="notice-go" href="{noticeurl}">告示{"記事" if port else "索引"}<span aria-hidden="true"> ↗</span></a>{qs}</div></form></div></section>
{resources}{"<div class='wrap'>"+air_entry()+download_bar('')+"</div>" if not port else ""}<div class="wrap layout"><aside><h2 class="aside-title">{i("folder")}分野で探す</h2><div class="trades">{sidebar}</div>
<div class="sidefoot"><b>資料の読み方</b>原典の版や対象機種、採用されている仕様を確認してください。<p style="margin-top:10px"><a href="#sources">参照資料を見る →</a></p></div></aside>
<section id="list"><div class="bar"><div class="hflex"><h2 id="title">記事一覧</h2><span class="count" id="count" aria-live="polite">{len(data)} 件</span></div>
<div class="filters"><select id="trade-m" aria-label="分野">{options(trades)}</select><select id="phase" aria-label="工程"><option value="">全工程</option>{options(['設計','積算','施工','検査','保全'])}</select><select id="org" aria-label="出典"><option value="">全出典</option>{options(list(dict.fromkeys(origin(u) for x in data for l,u in x['refs'])))}</select><button class="bt printer" id="print" title="表示中の全記事を印刷" aria-label="印刷">{i("print")}<span class="mobileHide">印刷</span></button></div></div>
<div class="tabs">{buttons}<button class="reset" id="clear" hidden>条件を解除</button></div>
{tagpanel()}
<div id="tools" class="tools" hidden><button class="bt primary" id="combine">本文と質問をまとめてコピー</button></div>
<div class="empty" hidden><b id="emptyTitle"></b><p id="emptyBody"></p><button class="bt reset">全記事に戻る</button></div>
<div class="entries">{cards}</div><div class="up"><a href="#all">記事一覧の先頭へ ↑</a></div></section></div></div>
{sources(port)}{directory}{about}{ai_page(True) if port else ''}</main>'''
 return htmlpage(body,port=port,index=True)
def article(x):
 g=x['group'];related=[y for y in data if y['group']==g and x!=y][:4]
 relatedhtml=''.join(f'<a href="{y["id"]}.html">{esc(y["title"])} →</a>' for y in related)
 body=f'''<main class="wrap page"><article class="panel record"><div class="meta"><a class="back" href="../index.html#{x['id']}">← 記事一覧　/　{x['trade']}</a>{pin(x)}</div>
{tag(x)}<h1 class="topic">{esc(x['title'])}</h1>
{inner(x,True)}<div class="related"><h2>{esc(g)}の関連記事</h2>{relatedhtml}<a href="../t/{topics[g]}.html">このテーマをまとめて読む →</a></div>
<p class="legal">技術手帳　／　{"2026.12.27" if x["id"] in electric_ids or x["id"] in renov_ids else "2026.12.26"}　資料の読み方は <a href="../index.html#about">サイト案内</a> をご覧ください。</p></article></main>'''
 return htmlpage(body,title=x['title'],prefix='../')
def switching_intro():
    links=[('sw501','計画と指揮'),('sw504','仮設と逆充電'),('sw505','負荷停止とMCCB'),
           ('sw506','開閉サージ'),('sw507','UGSとDSの開放'),('sw509','着手と試送電'),
           ('sw511','復電とLBS'),('sw513','一括励磁と事故例'),('sw515','復旧確認')]
    assert all(k in switch_ids for k,_ in links)
    toc=''.join(f'<a href="#{k}">{label}<small>{k.upper()}</small></a>' for k,label in links)
    return ('<p>計画停電の手順書を、単線結線図と照合するための解説です。負荷を止める操作、作業のための安全措置、復電時の励磁を順に検討します。</p>'
            '<div class="rule">記事番号は操作順を示しません。個別の操作票や事故後の再投入には使えません。現地と計画が異なる場合は操作を保留し、保安担当者と作業指揮者に確認してください。</div>'
            f'<div class="eltoc" aria-label="停電と復電の論点">{toc}<a href="../review/?work=el-switching">確認項目を開く <small>チェック表 →</small></a></div>')

def topic(g):
 group=[x for x in data if x['group']==g]
 case_notes=''.join(f'<a href="../n/{k}.html">{esc(by_id[k]["title"])} →</a>' for k in case_back.get(topics[g],[]))
 if case_notes:case_notes='<div class="related"><h2>関連する監査・事故事例</h2>'+case_notes+'</div>'
 intro=switching_intro() if topics[g]=='sw501' else '<p>このテーマの解説、条件、出典をまとめました。ウェブを読めるAIにこのページのURLを渡して質問できます。</p>'
 docs=''.join(f'<article class="record" id="{x["id"]}">{tag(x)}<h2 class="topic"><a href="../n/{x["id"]}.html">{esc(x["title"])}</a></h2>{inner(x,True)}</article>' for x in group)
 body=f'''<main class="wrap page"><div class="panel collection"><a class="back" href="../index.html#themes">← テーマ別一覧</a><h1>{esc(g)}　{len(group)}件</h1>{intro}{sharebar("",g)}<div class="tools"><button class="bt" id="topicCopy">{i("copy")}本文と質問をまとめてコピー</button><a href="../ai/">AIと使う方法 →</a></div>{docs}{case_notes}</div></main>'''
 return htmlpage(body,title=g,prefix='../')
# Curated sets keep source conditions separate from the reader's project.
by_id={x['id']:x for x in data}
# Renovation topics are listed once. Cross-discipline scenarios can reuse any permanent ID.
renov_groups=[
 ('basis','既存遡及と現況調査','ra401 ra405 ra409 ra413','確認済証や検査済証、工事履歴を照らし、法令ごとに基準時と現行適合の範囲を決める。'),
 ('reuse','既設流用と取外し','ra425','残す、外して戻す、撤去する。器具別に調査と試験の数量を見積もる。'),
 ('calc','電気設備の設計計算','dc401 dc405 dc409 dc413 dc417 dc421','変圧器二次端から負荷まで、短絡電流、保護協調、熱耐量、運転時と始動時の電圧をたどる。'),
 ('split','電気と機械の工事区分','mx401 mx405 mx409 mx413 mx417 mx421','機器ごとに信号を出す端子から受ける端子まで追い、供給、取付け、配線、設定、試験を割り振る。'),
 ('fd','消防法と消防庁の質疑','ff401 ff405 ff409 ff413 ff416 ff421','建築基準法とは別に防火対象物と設備の種類を特定し、変更履歴や所轄の運用を確認する。'),
 ('cable','電線管内の許容電流','ca401 ca405','管内と地中管路、3心と単心3個よりを区別する。メーカー資料の発行年と計算条件を記録する。'),
 ('arch','建築と設備の取り合い','ra417 ra421','増築面積の分母と控除用途を確定し、設備室、設備シャフト、排煙経路を図面で確認する。'),
 ('price','積算と設計変更','co401 co405 co409 co413','契約条件、未確定の施工条件、数量差の理由、工期への影響を分けて残す。'),
 ('supply','電力会社との事前協議','pg401 pg405 pg409 pg413','東京電力パワーグリッドの例。実施日、需要場所、引込方式、負担区分を確認する。'),
 ('school','学校の電源・照明・情報保障','sc401 sc405 sc409 sc413','授業中の同時使用と非常時の給電を分け、聞こえ方、見え方、停電時の動作も検討する。')]
renov_ids={x['id'] for x in renovation}
renov_heads={topics[x['group']] for x in renovation}
renov_sets=[]
renov_section={}
for slug,label,heads,note in renov_groups:
    keys=[x['id'] for h in heads.split() for x in members(by_id[h]['group'])]
    renov_sets.append(('reno-'+slug,label,' '.join(keys)))
    for k in keys:renov_section[k]=slug
assert collections.Counter(k for _,_,s in renov_sets for k in s.split())==collections.Counter(renov_ids)
assert {h for _,_,hs,_ in renov_groups for h in hs.split()}==renov_heads
scenarios=[
 ('records','まず現況を整理したい','建築行為と基準時を特定し、資料不足を記録。消防と電気の適用も独立して確認。','ra401 ra402 ra404 ra405 ra408 ra411 ff401'),
 ('capacity','変圧器を大きくする','新旧の容量と％インピーダンスをそろえ、設置点の故障電流と既設保護器の能力を照合。','dc401 dc405 dc407 dc409 dc410 dc413 ra412'),
 ('wire','既設幹線に負荷を足す','区間ごとにケーブルの構造と周囲条件を確認。常時の許容電流と事故時の保護を別々に見る。','ra412 ca401 ca404 ca405 dc413 dc420 dc421'),
 ('room','内装・天井を改修する','主要構造部と避難経路を確認し、照明を戻す費用、感知器の変更、復旧試験を拾う。','ra402 ra414 ra425 ra427 ff417 ff419 mx424'),
 ('control','空調機と制御盤を替える','制御点の仕様と残す機能を書き出し、動力と監視・防災の両方で端子と試験を突き合わせる。','mx401 mx404 mx406 mx409 mx412 mx423 mx424')]
for slug,label,_,ids in scenarios:
    assert set(ids.split())<=renov_ids
    renov_sets.append(('path-'+slug,label,ids))
def renonav():
    guides=[]
    for slug,label,note,keys in scenarios:
        links=''.join(f'<a href="../n/{k}.html"><small>{k.upper()}</small> {esc(by_id[k]["title"])}</a>' for k in keys.split())
        guides.append(f'<details><summary>{label}</summary><p>{note}</p><div class="pathlinks">{links}</div><a class="bt" href="../review/?work=path-{slug}">{len(keys.split())}件をチェック表で開く →</a></details>')
    return '<div class="pathbox"><h2>工事内容から確認順を選ぶ</h2>'+''.join(guides)+'</div>'
def renovation_page():
    total=len(renovation)
    menu=[];blocks=[]
    for slug,label,heads,note in renov_groups:
        groups_html=[];count=0
        for head in heads.split():
            group=by_id[head]['group']
            rows=[]
            for x in members(group):
                k=x['id'];count+=1
                terms=' '.join(x['tags']+[k,x['trade'],x['phase'],x['level'],group,x['body'],x['kind'],reference_labels(x)])
                rows.append(f'<li data-terms="{esc(terms)}" data-kind="{slug}" data-tags="{esc(" ".join(x["tags"]))}" data-phase="{x["phase"]}" data-source="{x["trade"]}"><a href="../n/{k}.html"><small>{k.upper()}</small><span>{esc(x["title"])}</span><em>{x["kind"]}</em></a></li>')
            groups_html.append(f'<section class="notice-group" id="theme-{head}"><h3>{esc(group)}</h3><ul>{"".join(rows)}</ul><a class="whole" href="../t/{head}.html">解説・出典をまとめて読む →</a></section>')
        menu.append(f'<a href="#{slug}">{label} <small>{count}</small></a>')
        plus='<a href="../ampacity/">許容電流表を選ぶ →</a>　' if slug=='cable' else ''
        blocks.append(f'<section class="case-area" id="{slug}"><div class="area-title"><h2>{label}</h2><a href="#lookup">索引へ ↑</a></div><p class="elpoint">{note}　{plus}<a href="../review/?work=reno-{slug}">チェック表で開く →</a></p>{"".join(groups_html)}</section>')
    body=f"""<main class="wrap page"><div class="panel notice-index case-index electric-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">RENOVATION　/　設備設計</div>
<h1>改修設計の手引き</h1>
<p>既設を残せるか、何を計算し直すか、誰がどこまで施工するか。設計図書を照合するための{len(renov_heads)}テーマ・{total}記事です。</p>
{renonav()}
<h2 class="rtop">分野別に探す</h2>
<div id="caseFilters" hidden>
<div class="case-query"><label class="search">{i('search')}<input id="caseFind" type="search" maxlength="100" aria-label="改修の記事を検索" placeholder="例　非常照明、短絡、感知器、パルス幅"></label>
<select id="casePhase" aria-label="工程"><option value="">全工程</option>{options(sorted(set(x['phase'] for x in renovation)))}</select>
<select id="caseSource" aria-label="分野"><option value="">全分野</option>{options([t for t in trades[1:] if any(x['trade']==t for x in renovation)])}</select></div>
<div class="case-tools"><b id="caseCount" role="status">{total} 件</b><button class="bt" id="caseClear">条件を解除</button><button class="bt" id="caseShare" aria-describedby="caseShareNote">{i('link')}検索URLをコピー</button></div><p id="caseShareNote" class="notice-tip" hidden>共有URLには検索語も含まれます。</p></div>
<div class="eltoc">{''.join(menu)}</div>
<p class="notice-tip">工事別の確認順は設計上の提案です。既存不適格の扱いは規定・時点・工事内容ごとに確認します。図面や履歴が足りない箇所は保留し、根拠を補ってください。</p>
<p id="caseNone" hidden>該当する記事がありません。条件を減らすか、<a href="../index.html#all">全記事</a>で検索してください。</p>
{''.join(blocks)}</div></main>"""
    return htmlpage(body,title='改修設計の手引き　既存遡及・既設流用と工事区分',prefix='../')

def ampacity_page():
    source='https://www.swcc.co.jp/sfcc/products/pdf/SFCC_Catlog_S_web.pdf#page='
    doc='https://www.jcma2.jp/jcs/jcsnews/individual.html?entry_id=1431'
    rows=[
     ('cv','600V CV・CVD・CVT／EM 600V CE/F・CED/F・CET/F',36,'下段。CVは2心・3心、CVDは単心2個より、CVTやEM-CETは単心3個よりの列。表中の管サイズも確認。',37),
     ('vvf','600V VVF',34,'VVFの電線管布設欄。導体径（mm）と2心・3心を確認。VVの表とは別。',0),
     ('eef','EM 600V EEF/F',35,'電線管布設欄。導体径（mm）で選ぶ。VVFと絶縁体許容温度・補正係数が異なる。',0),
     ('hv','3.3kV・6.6kV CV／CVT・EM高圧ケーブル',38,'下段。対象形名・3心とトリプレックス形を確認。低圧用の表は使わない。',39)]
    cards=[];selects=''
    for k,name,num,tip,buried in rows:
        selects+=f'<option value="{k}">{name}</option>'
        for route,pg,where in [('pipe',num,tip),('air',num,'気中・暗渠布設の欄。条数、配列、離隔の条件と温度の基準を確認。'),('earth',buried,'直埋と管路で表が分かれる。管路は孔数・条数・配置図を照合する。')]:
            if not pg:continue
            label={'pipe':'電線管内・1条','air':'気中・暗渠','earth':'地中'}[route]
            cards.append(f'<article data-cable="{k}" data-route="{route}"><small>{label}</small><h3>{name}</h3><p>{where}</p>{anchor(source+str(pg),f"SFCC　{pg}頁を開く")}</article>')
    related=''.join(f'<a href="../n/{x["id"]}.html">{esc(x["title"])}</a>' for x in renovation if x['id'].startswith('ca'))
    body=f"""<main class="wrap page"><div class="panel notice-index ampindex">
<a class="back" href="../renovation/#cable">← 改修設計の手引き</a><div class="kicker">CABLE　/　許容電流</div>
<h1>ケーブルの許容電流表を探す</h1>
<p>種類と布設方法から、SFCCの公開カタログの該当ページを開けます。電線管内は気中・暗渠に1条を布設する場合の案内です。</p>
<div class="ampselect" hidden><label>ケーブル<select id="wire"><option value="">すべての種類</option>{selects}</select></label>
<label>布設方法<select id="route"><option value="pipe">電線管内・1条</option><option value="air">気中・暗渠（管外）</option><option value="earth">地中（直埋・管路）</option><option value="multi">同一管内・複数条</option><option value="">すべての掲載表</option></select></label></div>
<div class="ampwarn"><strong>採用前に規格の版を確認</strong><p>参照資料は2024年9月表記。低圧用の{anchor(doc,"JCS 0168-2は2026年2月に改正")}され、再計算が行われました。下記はメーカー資料の掲載例で、改正版や内線規程の表との一致は未確認です。</p></div>
<p role="status" id="ampinfo" hidden></p><div class="ampgrid">{''.join(cards)}</div>
<p class="notice-tip">同一管に複数条を収める場合は、この管内1条表だけでは判断できません。ケーブルの構造、通電条件、管の仕様と周囲温度を添えてメーカーに照会してください。</p>
<div class="ampmore"><h2>照合の例　600V CVT 60mm²</h2>
<p>SFCC 36頁の周囲40℃、単心3個より・1条の例。<strong>気中・暗渠は210A、同頁の電線管内（表の管サイズ51mm）は150A</strong>です。布設方法が変わる位置を幹線図に残し、区間ごとの温度と採用条件を比較します。これだけで回路の適否は確定しません。</p>
<p>{anchor(source+'36','SFCC 36頁 上段と下段を比較')}　{anchor('https://www.kitaniti-td.co.jp/technical/08/02_04h/index08_02_04h.html','北日本電線の600V CV管内表（1996年表記）')}</p></div>
<h2 class="rtop">計算書を読むときの注意点</h2><div class="pathlinks">{related}</div><a class="whole" href="../review/?work=path-wire">既設幹線のチェック表を開く →</a>
</div></main>"""
    return htmlpage(body,title='ケーブルの許容電流表を探す　電線管内・気中・地中',prefix='../')


spec_books={
 'pe':('都・電気','東京都電気設備工事標準仕様書','令和8年4月版','https://www.zaimu.metro.tokyo.lg.jp/kenchiku/eizen/siyousho_enasi','r8-tmg-elec-standard-spec-pdf'),
 'pm':('都・機械','東京都機械設備工事標準仕様書','令和8年4月版','https://www.zaimu.metro.tokyo.lg.jp/kenchiku/eizen/siyousho_enasi','r8-tmg-mech-standard-spec'),
 'nr':('国・改修電気','公共建築改修工事標準仕様書（電気設備工事編）','令和7年版・5月12日改定','https://www.mlit.go.jp/gobuild/gobuild_tk4_000019.html','001888847.pdf'),
 'ne':('国・電気','公共建築工事標準仕様書（電気設備工事編）','令和7年版・5月12日改定','https://www.mlit.go.jp/gobuild/gobuild_tk4_000017.html','001888825.pdf'),
 'nm':('国・機械','公共建築工事標準仕様書（機械設備工事編）','令和7年版・11月5日修補','https://www.mlit.go.jp/gobuild/gobuild_tk6_000058.html','001967513.pdf'),
 'na':('国・建築','公共建築工事標準仕様書（建築工事編）','令和7年版・5月12日改定','https://www.mlit.go.jp/gobuild/kenchiku_hyoushi.html','001888816.pdf')}
spec_ids={x['id'] for x in specs}
spec_groups={g:k for g,k in topics.items() if k in spec_ids}
assert all(x['kind']=='標準仕様' and x['body'].count('\n')==1 and '標準仕様書' in x['tags'] and x['group'] in spec_groups and spec_books[x['id'][:2]][4] in x['refs'][0][1] and all('#page=' in u for l,u in x['refs']) for x in specs)
assert all(all(x['id'][:2]==key[:2] for x in members(g)) for g,key in spec_groups.items())
spec_pairs=collections.defaultdict(list)
for pair in [
 'sw503 co401','sw505 sw506','sw507 sw511','sw508 sw509','sw510 x218','sw510 x219',
 'sw512 sw513','sw513 sw514','sw513 nr215','sw515 nr211','sw515 dc424',
 'ra401 ff401','ra402 ra409','ra403 ra408','ra404 ff405','ra405 ra407','ra406 ra401','ra408 f01','ra409 ra411',
 'ra410 dc401','ra412 ca401','ra412 dc413','ra413 ra414','ra415 ra416','ra417 ra418','ra418 ra420','ra419 ra424',
 'ra420 ra421','ra425 ra426','ra427 ra425','ra428 nr211','ca401 ca404','ca401 ca405','ca402 ca408','ca403 ca406',
 'dc401 j02','dc412 e04','dc417 g09','dc422 ne224','ff411 c115','ff417 ff419','ff424 nr207','mx405 mx406','mx423 mx424',
 'mx409 mx404','sc405 b12','sc412 a119','sc413 y04','sc414 sc413','pg415 y03','co401 nr207','co413 nq224',
 'nq202 q106','nq205 nq207','nq207 ne235','nq208 f01','nq209 k05','nq212 ne245','nq213 pe220','nq214 pe230','nq215 pe206',
 'nq216 ne224','nq217 ne201','nq218 ne241','nq220 z09','nq221 pe344','nq222 pe329','nq223 pe153','nq224 nr219','nq225 nr202',
 'zi201 ne215','zi202 z08','zi203 z05','zi204 z06','zi206 e02','zi207 zi206','zi209 k07','zi212 z09','zi214 nq220',
 'nr201 nq223','nr207 e07','nr208 e06','nr209 ne226','nr210 ne209','nr217 ne244','nr219 ne224','nr221 ne237','nr224 s04',
 'pe201 nr212','pe201 pe128','pe203 e14','pe217 e21','pe224 e23','pe230 e25','pe235 g23','pe241 g03','pe302 pe303','pe304 pe305',
 'pe331 u02','pe338 a101','pe341 s04','pe344 ne141','ne208 ne210','ne213 k03','ne217 nr201','ne218 nr208','ne223 e16',
 'pe101 na106','pe101 na107','pe102 pm143','pe104 pm146','pe105 pm148','pe106 nm130','pe111 pm101','pe112 pm134',
 'pe113 nm127','pe116 pe119','pe120 ne130','pe123 e01','pe125 nm120','pe137 pe139','pe147 ne136','pe148 ne137',
 'pe154 pm155','pe156 ne132','pe157 ne134','pm101 nm101','pm102 nm101','pm107 nm107','pm108 ne144','pm112 nm133',
 'pm114 nm125','pm116 nm126','pm117 nm127','pm119 nm130','pm124 nm135','pm125 nm136','pm138 na115','pm139 ne108',
 'pm145 nm142','pm146 nm142','pm156 nm131','ne105 na101','ne110 nm136','ne122 na102','ne129 ne125',
 'ne131 pe123','ne134 ne135','ne140 nm124','ne141 nm126','ne143 nm125','ne144 nm136','na114 nm142',
 'na101 na103','na114 na115','na115 na124','na107 na109','nm138 nm139','nm142 nm151']:
    a,b=pair.split()
    assert {a,b}<=by_id.keys()
    spec_pairs[a].append(b)
    spec_pairs[b].append(a)
def specset(slug,label,heads):
    return ('spec-'+slug,label,' '.join(x['id'] for x in specs if topics[x['group']] in heads.split()))
spec_sets=[
 ('spec-tokyo-air','都｜空調更新と電源','pm101 pm102 pm103 pm106 pm107 pm112 pm113 pm125 pm137 pm138 pm139 pm143 pm145 pm146 pm149 pm150 pm151 pm155 pm156 pe104 pe106 pe111 pe116 pe154'),
 ('spec-gov-air','国｜空調・換気と電源','nm101 nm102 nm103 nm108 nm110 nm120 nm121 nm133 nm134 nm136 nm137 nm138 nm139 nm140 nm141 nm142 nm151 ne103 ne107 ne108 ne144 na114 na115'),
 specset('te-wire','都｜配管・ラック・照明','pe101 pe107 pe113'),
 specset('te-power','都｜受変電・蓄電池','pe120 pe125 pe130'),
 specset('te-gen','都｜発電・太陽光','pe136 pe142'),
 specset('te-renew','都｜LAN・電気改修','pe147 pe153'),
 specset('tm-controls','都｜機器電源・計装','pm101 pm108 pm114 pm120'),
 specset('tm-water','都｜衛生器具・ポンプ','pm126 pm131'),
 specset('tm-renew','都｜機械改修・アンカー','pm137 pm143 pm150'),
 specset('ne-power','国｜受変電・試運転','ne101 ne107 ne130'),
 specset('ne-wire','国｜配線・地中・接地','ne111 ne115 ne119 ne125'),
 specset('ne-data','国｜通信・監視・医用','ne136 ne140 ne145'),
 specset('nm-panel','国｜電動機・附属盤','nm101 nm107 nm113'),
 specset('nm-control','国｜計装・中央監視','nm119 nm125 nm131'),
 specset('nm-system','国｜換気・昇降機・ガス','nm137 nm143 nm149'),
 specset('na-structure','国｜躯体・天井開口','na101 na106 na112'),
 specset('na-finish','国｜防水・壁・二重床','na118 na124')]
# Each heading names the first permanent article ID in a complete theme.
electric_blocks=[
 ('el-branch','分岐回路と地絡保護','zi201 zi206','盤表の遮断器と接続する負荷を一組にし、適用項と例外の根拠を回路別に残す。'),
 ('el-line','地中電線と他設備の交差','zi211','地下埋設物図に電圧と管理者を書き込み、接近部を断面で確認する。'),
 ('el-count','ケーブル・管路と貫通の拾い','nq201 nq206','共用する経路と個々の配線を分け、開口、端末、接続の単価範囲を照合する。'),
 ('el-qty','機器・外構・撤去の積算','nq212 nq218 nq223','機器表と盤見積を対応付け、内蔵品の重複や別置品、試験費の漏れを探す。'),
 ('el-move','躯体と既設盤の改修','nr201 nr207','撤去、流用、新設を色分けし、周囲の復旧、仮設期間、再接続の条件を決める。'),
 ('el-commission','受変電改修と機能の引継ぎ','nr212 nr217 nr222','既存の記録から更新後の試験項目を作り、他盤・防災・通信に影響する作業を拾う。'),
 ('el-intake','高圧引込み・受電盤・監視','pe201 pe207 pe212','引込みから変圧器、保護・監視まで、単線図を仕様書と機器表に対応させる。'),
 ('el-switching','高圧受電設備の停電・復電','sw501','開閉器の前後の充電範囲、作業に入る条件、復電時に同時に励磁される変圧器を照合する。'),
 ('el-dc','整流器・UPS・蓄電池','pe217 pe223','運転モード別に、給電先、容量、警報、連系の条件を整理する。'),
 ('el-generation','発電設備・太陽光と更新調査','pe228 pe235 pe241','発電容量と併せて、燃料、補機、設置環境、連系条件、切替時に残る機能を調べる。'),
 ('el-light','照明・制御・コンセント','ne201 ne207 ne213','器具表と天井伏図、制御区分、床詳細を照らし、取付けと操作の条件を整理する。'),
 ('el-motor','分電盤と動力制御盤','ne217 ne223','盤種、スターター、変圧器、操作電圧と機械側端子の対応を見る。'),
 ('el-routing','配線・電熱・雷保護','ne228 ne233 ne237 ne241','ルートが変わる部分、建物の継ぎ目、屋上や屋外の納まりを断面・詳細図に反映する。'),
 ('el-lan','構内LAN・電話・時計','pe301 pe306 pe311','実装するポート、給電、予備、停電時の動作を端末側から確認する。'),
 ('el-sound','放送・映像・呼出し・共聴','pe316 pe321 pe326','操作する場所と音声や映像が届く先を平面図と系統図で往復する。'),
 ('el-bms','カメラ・入退室・火報・監視','pe330 pe334 pe338 pe342','機器ごとに検知、表示、記録、連動のどこまでを要求するか、見積先と試験方法を決める。')]
electric_ids={x['id'] for x in electric}
electric_heads={topics[x['group']] for x in electric}
assert electric_heads=={k for _,_,heads,_ in electric_blocks for k in heads.split()}
electric_sets=[]
for slug,label,heads,_ in electric_blocks:
    entries=[x for x in electric if topics[x['group']] in heads.split()]
    assert len({x['id'][:2] for x in entries})==1
    is_book=entries[0]['id'] in spec_ids
    key=entries[0]['id'][:2]
    label={'sw':'停復電','zi':'電技解釈','nq':'国・積算','pe':'都電気','nr':'国改修','ne':'国電気'}[key]+'｜'+label
    record=(('spec-' if is_book else '')+slug,label,' '.join(x['id'] for x in entries))
    electric_sets.append(record)
    if is_book:spec_sets.append(record)
assert collections.Counter(k for _,_,keys in electric_sets for k in keys.split())==collections.Counter(electric_ids)
def electric_page():
    total=len(electric)
    kinds={'zi':'電技解釈','nq':'数量積算','nr':'国・改修','pe':'都・電気','ne':'国・電気','sw':'停復電'}
    tabs=f'<button data-kind="" aria-pressed="true">すべて <b>{total}</b></button>'
    for key,name in kinds.items():
        n=sum(x['id'].startswith(key) for x in electric)
        tabs+=f'<button data-kind="{key}" aria-pressed="false">{name} <b>{n}</b></button>'
    toc=[]; sections=[]
    for (slug,label,heads,point),(condition,_,keys) in zip(electric_blocks,electric_sets):
        gs=[]
        for head in heads.split():
            group=by_id[head]['group']
            links=[]
            for x in members(group):
                k=x['id']
                terms=' '.join(x['tags']+[k,x['trade'],x['phase'],x['level'],group,x['body'],reference_labels(x)])
                links.append(f'''<li data-terms="{esc(terms)}" data-kind="{k[:2]}" data-tags="{esc(' '.join(x['tags']))}" data-phase="{x['phase']}" data-source="{x['trade']}"><a href="../n/{k}.html"><small>{k.upper()}</small><span>{esc(x["title"])}</span><em>{x['phase']}</em></a></li>''')
            gs.append(f'''<section class="notice-group" id="theme-{head}"><h3>{esc(group)}</h3><ul>{''.join(links)}</ul><a class="whole" href="../t/{head}.html">解説・出典をまとめて読む →</a></section>''')
        toc.append(f'<a href="#{slug}">{esc(label)} <small>{len(keys.split())}</small></a>')
        sections.append(f'''<section class="case-area" id="{slug}"><div class="area-title"><h2>{esc(label)}</h2><a href="#lookup">索引へ ↑</a></div>
<p class="elpoint">{esc(point)}　<a href="../review/?work={condition}">チェック表で開く →</a></p>{''.join(gs)}</section>''')
    body=f'''<main class="wrap page"><div class="panel notice-index case-index electric-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">ELECTRICAL　/　設計・積算</div>
<h1>電気設備工事の設計と積算</h1>
<p>機器の選定から工事費の拾い方まで、設計図書を作るときに役立つ{len(electric_heads)}テーマ・{total}記事です。各テーマの末尾から本文と出典をまとめて読めます。</p>
<div id="caseFilters" data-scope="specs" hidden><div class="case-tabs" role="group" aria-label="根拠を選択">{tabs}</div>
<div class="case-query"><label class="search">{i('search')}<input id="caseFind" type="search" maxlength="100" aria-label="電気の記事を検索" placeholder="例　停復電、LBS、PoE、149条、盤改造"></label>
<select id="casePhase" aria-label="工程"><option value="">全工程</option>{options(['設計','積算','施工','検査','保全'])}</select>
<select id="caseSource" aria-label="分野"><option value="">全分野</option>{options(['電気設備','通信・防災','構内外構'])}</select></div>
<div class="case-tools"><b id="caseCount" role="status">{total} 件</b><button class="bt" id="caseClear">条件を解除</button><button class="bt" id="caseShare" aria-describedby="caseShareNote">{i('link')}検索URLをコピー</button></div><p id="caseShareNote" class="notice-tip" hidden>共有URLには検索語も含まれます。</p></div>
<div class="eltoc">{''.join(toc)}</div>
<p class="notice-tip">電技解釈は省令への適合方法、標準仕様書は契約で採用する工事条件、数量積算基準は数量の算定方法です。国の通常の工事と改修、都の適用条項や特記を確認してください。計算例・図面の照合方法は編集上の提案です。</p>
<div class="case-shortcuts"><strong>あわせて探す</strong><a href="../specs/">標準仕様書</a><a href="../notices/">告示</a><a href="../cases/">監査・事故</a><a href="../fire/">消防審査</a><a href="../ghp/">GHP更新</a><a href="../ai/">全テーマ</a></div>
<p id="caseNone" hidden>該当する記事がありません。条件を減らすか、<a href="../index.html#all">記事一覧</a>で全分野から探してください。</p>
{''.join(sections)}</div></main>'''
    return htmlpage(body,title='電気設備工事の設計と積算',prefix='../')


assert {k for _,_,s in spec_sets for k in s.split()}==spec_ids
def spec_index():
    total=len(specs)
    tabs=f'<button type="button" data-kind="" aria-pressed="true">すべて <b>{total}</b></button>'
    sections=[]
    for code,(name,book,edition,landing,filename) in spec_books.items():
        entries=[x for x in specs if x['id'].startswith(code)]
        url=entries[0]['refs'][0][1].split('#')[0]
        tabs+=f'<button type="button" data-kind="{code}" aria-pressed="false">{name} <b>{len(entries)}</b></button>'
        groups_html=[]
        for group,head in spec_groups.items():
            if head[:2]!=code:continue
            links=[]
            for x in members(group):
                number=x['id']
                ref=x['refs'][0][0]
                clause=ref.split('年版')[-1].replace('（修補版）','').split('（PDF')[0].strip()
                if len(x['refs'])>1:clause+=' ほか'
                terms=' '.join(x['tags']+[x['trade'],x['phase'],x['body'],group,reference_labels(x),name,number,book,edition,x['level']])
                links.append(f'''<li data-terms="{esc(terms)}" data-tags="{esc(' '.join(x['tags']))}" data-kind="{code}" data-phase="{x['phase']}" data-source="{esc(x['trade'])}"><a href="../n/{number}.html"><small>{number.upper()}</small><span>{esc(x['title'])}</span><em>{x['phase']}　/　{esc(clause)}</em></a></li>''')
            groups_html.append(f'''<section class="notice-group" id="theme-{head}"><h3>{esc(group.split("｜")[-1])}</h3><ul>{''.join(links)}</ul><a class="whole" href="../t/{head}.html">このテーマをまとめて読む・AIに渡す →</a></section>''')
        sections.append(f'''<section class="case-area" id="{code}"><div class="area-title"><h2>{esc(book)}</h2><a href="#lookup">絞り込みへ ↑</a></div><div class="edition">{edition}　{anchor(url,'原典PDF')}　{anchor(landing,'公式掲載元')}</div>{''.join(groups_html)}</section>''')
    body=f'''<main class="wrap page"><div class="panel notice-index case-index spec-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">SPECIFICATIONS　/　東京都・国土交通省</div>
<h1>標準仕様書から探す</h1>
<p>東京都の電気・機械は令和8年版、国の公共建築工事と電気設備の改修工事は令和7年版。国の機械編は11月5日の修補を反映しています。</p>
<div id="caseFilters" data-scope="specs" hidden>
<div class="case-tabs" role="group" aria-label="仕様書を選択">{tabs}</div>
<div class="case-query"><label class="search">{i('search')}<input id="caseFind" type="search" maxlength="100" aria-label="仕様書の記事を検索" placeholder="例　吊りボルト、GHP、2.13.9"></label>
<select id="casePhase" aria-label="工程"><option value="">全工程</option>{options(['設計','積算','施工','検査','保全'])}</select>
<select id="caseSource" aria-label="分野"><option value="">全分野</option>{options([t for t in trades[1:] if any(x['trade']==t for x in specs)])}</select></div>
<div class="case-tools"><b id="caseCount" role="status">{total} 件</b><button class="bt" id="caseClear">条件を解除</button><button class="bt" id="caseShare" aria-describedby="caseShareNote">{i('link')}検索URLをコピー</button></div><p id="caseShareNote" class="notice-tip" hidden>コピーするURLには検索語も含まれます。</p></div>
<div class="case-shortcuts"><strong>工事別チェック</strong><a href="../review/?work=spec-tokyo-air">都の空調更新</a><a href="../review/?work=spec-te-power">都の受変電・蓄電池</a><a href="../review/?work=spec-gov-air">国の空調・換気</a></div>
<p class="notice-tip">工事で採用された仕様書・版・特記が出発点です。都と国の条件を一律に重ねず、国の改修工事標準仕様書が指定された工事では、そちらの条項と参照先を確認してください。</p>
<p id="caseNone" hidden>該当する記事がありません。仕様書や工程の選択を解除するか、検索語を減らしてください。</p>
{''.join(sections)}</div></main>'''
    return htmlpage(body,title='標準仕様書から探す　東京都・国土交通省',prefix='../')



case_kinds={'audit':'工事監査事例','accounts':'会計検査事例','accident':'事故事例'}
case_codes={v:k for k,v in case_kinds.items()}
case_sections=[
 ('tokyo','東京都の工事監査','q101 q106 q112 q117 q121'),
 ('cities','市の工事監査','q301 q306 q311 q316 q319'),
 ('national','会計検査院の検査報告','q201 q205 q210 q214 q217 q220'),
 ('electrical','電気事故・波及事故','x201 x206 x211 x216 x220'),
 ('workplace','作業中の事故','x101 x106 x109 x113 x116'),
 ('public','埋設物・架空線・第三者被害','x301 x306 x310')]
case_sets=[
 ('audit-design','電源・照明の設計','q101 q103 q102 q104 q105 q205 q206 q207 q221 q222 q312 q316'),
 ('audit-cost','積算・見積査定','q106 q107 q108 q109 q110 q111 q112 q201 q202 q203 q204 q301 q302 q303 q304 q305 q306 q307 q308 q309 q310 q311'),
 ('audit-contract','契約・変更・補助金','q113 q114 q115 q116 q214 q215 q216 q313 q314 q315 q319 q320 q323 q324'),
 ('audit-field','監督・検収・記録','q117 q118 q119 q120 q121 q122 q123 q124 q125 q208 q209 q210 q211 q212 q213 q217 q218 q219 q220 q317 q318 q321 q322'),
 ('safe-electric','電気事故・復電','x201 x202 x203 x204 x205 x211 x212 x213 x214 x215 x216 x217 x218 x219 x220 x221 x222 x223 x224'),
 ('safe-site','感電・撤去・火気','x101 x102 x103 x104 x105 x106 x107 x108 x109 x110 x111 x112 x113 x114 x115'),
 ('safe-lift','搬入・足場・架空線','x116 x117 x118 x119 x206 x207 x208 x209 x306 x307 x308'),
 ('safe-public','掘削・第三者被害','x210 x301 x302 x303 x304 x305 x309 x310 x311 x312 x313 x314'),
 ('cases-hvac','学校の空調更新','q101 q104 q107 q210 q211 q212 q213 q214 q312 q313 q317 q320 x106 x201 x102 x103 x116'),
 ('cases-power','受変電更新と停電','q101 q102 q103 q104 q108 q203 q207 q301 q311 q312 x201 x202 x204 x214 x215 x216 x217 x218 x219 x220 x224')]
assert {x['id'] for x in cases}==set(k for _,_,ids in case_sets for k in ids.split())
assert all(len(s.split())==len(set(s.split())) for _,_,s in case_sets)
assert sorted(topics[g] for g in set(x['group'] for x in cases))==sorted(k for _,_,ids in case_sections for k in ids.split())
case_topics={
 'q101':'j01 e21', 'q102':'a137 e21','q103':'t122 e21','q104':'e24 g10','q105':'e28',
 'q106':'e03 s06','q107':'m06 j08','q108':'e07','q109':'g06','q113':'d01','q114':'d01',
 'q117':'f01 c115','q120':'b01 b05','q124':'d05','q201':'d13 s06','q202':'e24',
 'q203':'g01','q206':'e21','q207':'j01','q210':'z01 j08','q211':'m06','q212':'m06',
 'q213':'m14','q217':'y01 y08','q218':'y08','q219':'y08','q301':'j01','q302':'e21',
 'q303':'a109','q304':'e28','q311':'j01','q312':'d09 j01','q316':'e21','q317':'m14',
 'q321':'p01','x101':'e07','x102':'m18','x103':'e07','x104':'e07','x105':'k01',
 'x106':'h01 h11','x107':'e07','x108':'e07','x111':'d05','x113':'a01','x115':'p09',
 'x201':'j08 e07','x202':'e07','x203':'e07','x204':'j01','x206':'d13','x208':'d13',
 'x210':'d09','x211':'j05','x215':'j05','x216':'j05','x217':'j05 sw501','x218':'j05 sw501',
 'x219':'a133 sw501','x220':'g01 sw501','x221':'d09','x224':'d09','x301':'d01','x302':'d01',
 'x303':'d01','x304':'z09','x305':'d01','x306':'d13','x307':'d13','x310':'c05'}
case_back=collections.defaultdict(list)
for ident,leads in case_topics.items():
    for lead in leads.split():
        assert lead==topics[by_id[lead]['group']]
        case_back[lead].append(ident)
def case_header(x):
    if x['kind']=='事故事例':return '公表資料にみる事故の経緯'
    if x['kind']=='会計検査事例':return '会計検査院の検査結果'
    status=next((t for t in ['指摘','意見・要望事項','要望','意見'] if t in x['tags']),'監査結果')
    return '工事監査での'+status.replace('事項','')
def case_page():
    n=len(cases)
    counts=collections.Counter(x['kind'] for x in cases)
    buttons=f'<button type="button" data-kind="" aria-pressed="true">すべて <b>{n}</b></button>'
    for code,kind in case_kinds.items():
        label=kind.removesuffix('事例')
        buttons+=f'<button type="button" data-kind="{code}" aria-pressed="false">{label} <b>{counts[kind]}</b></button>'
    sections=[]
    for slug,name,leads in case_sections:
        blocks=[]
        for k in leads.split():
            group=by_id[k]['group']
            links=[]
            for x in members(group):
                src=origin(x['refs'][0][1])
                terms=' '.join(x['tags']+[x['trade'],x['phase'],x['body'],group,reference_labels(x),name,x['id'],src,x['kind']])
                meta=src+'　/　'+x['phase']
                links.append(f'''<li data-terms="{esc(terms)}" data-tags="{esc(' '.join(x['tags']))}" data-kind="{case_codes[x['kind']]}" data-phase="{x['phase']}" data-source="{esc(src)}"><a href="../n/{x['id']}.html"><small>{x['id'].upper()}</small><span>{esc(x['title'])}</span><em>{meta}</em></a></li>''')
            blocks.append(f'''<section class="notice-group" id="theme-{k}"><h3>{esc(group)}</h3><ul>{''.join(links)}</ul>
<a class="whole" href="../t/{k}.html">このテーマの事例と確認方法をまとめて読む →</a></section>''')
        sections.append(f'''<section class="case-area" id="{slug}"><div class="area-title"><h2>{name}</h2><a href="#lookup">絞り込みへ ↑</a></div>{''.join(blocks)}</section>''')
    sources=sorted(set(origin(x['refs'][0][1]) for x in cases))
    body=f'''<main class="wrap page"><div class="panel notice-index case-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">CASE FILES　/　公共工事・設備工事</div>
<h1>監査と事故から学ぶ</h1>
<p>実際の指摘や事故から、図面・積算書・施工計画のどこを確かめるかを探せます。公表された経緯と技術手帳の確認例を分けて掲載しています。</p>
<div id="caseFilters" hidden><div class="case-tabs" role="group" aria-label="事例の種類">{buttons}</div>
<div class="case-query"><label class="search">{i('search')}<input type="search" id="caseFind" aria-label="事例を検索" placeholder="例　変圧器、接地、冷媒管、設計変更" maxlength="100"></label>
<select id="casePhase" aria-label="工程"><option value="">全工程</option>{options(['設計','積算','施工','検査','保全'])}</select>
<select id="caseSource" aria-label="公表元"><option value="">全公表元</option>{options(sources)}</select></div>
<div class="case-tools"><b id="caseCount" role="status">{n} 件</b><button class="bt" id="caseClear">条件を解除</button><button class="bt" id="caseShare" aria-describedby="caseShareNote">{i("link")}検索URLをコピー</button></div><p id="caseShareNote" class="notice-tip" hidden>コピーするURLには検索語も含まれます。</p></div>
<div class="case-shortcuts"><strong>工事別チェック</strong><a href="../review/?work=cases-hvac">学校の空調更新</a><a href="../review/?work=cases-power">受変電更新と停電</a><a href="../review/?work=audit-cost">積算・見積査定</a></div>
<p class="notice-tip">自治体の工事監査と会計検査院の検査報告を区別しています。事故の原因には推定を含みます。金額や判定基準は当時の個別事例です。</p>
<p id="caseNone" hidden>該当する事例がありません。公表元や工程を解除するか、検索語を減らしてください。</p>
{''.join(sections)}</div></main>'''
    return htmlpage(body,title='工事監査・会計検査・事故事例',prefix='../')



# Each theme keeps its lead article as a stable URL.
fire_areas=[
 ('power','受変電設備','t101 t107 t116 t122'),
 ('backup','非常電源','t01 t06 a125 a129 a133 a137 t151'),
 ('air','空調・排煙','t127 v114 a101'),
 ('alarm','自火報・放送','a105 a109 a113 a117 a121'),
 ('escape','避難・消防活動','v120 v124 v101 v105 v109'),
 ('water','水系消火・電気室','t132 t142 t145'),
 ('sprinkler','消火栓・散水','v127 v131 v136 v141'),
 ('building','建築・改修','c101 c107 c111 c115 c119 c123')]
fire_topics=[topics[g] for g in groups if any(x['kind']=='消防審査基準' for x in members(g))]
assert sorted(fire_topics)==sorted(k for _,_,s in fire_areas for k in s.split())
fire_links={}
def fire_articles(leads):
    return [x for k in leads.split() for x in members(by_id[k]['group']) if x['kind']=='消防審査基準']
for slug,_,leads in fire_areas:
    for x in fire_articles(leads):
        fire_links[x['id']]=slug
fire_source='https://www.tfd.metro.tokyo.lg.jp/kouhyou/kijun/yobo/yobo_inspection.html'
def fire_page():
    nav=[];sections=[]
    for slug,name,leads in fire_areas:
        rows=fire_articles(leads)
        nav.append(f'<a href="#{slug}">{name}<b>{len(rows)}</b></a>')
        blocks=[]
        for k in leads.split():
            g=by_id[k]['group']
            index=[]
            for x in fire_articles(k):
                scope=' '.join(x['tags']+[x['id'],name,g,x['phase'],x['trade'],x['body'],reference_labels(x)])
                index.append(f'<li data-terms="{esc(scope)}"><a href="../n/{x["id"]}.html"><small>{x["id"].upper()}</small><span>{esc(x["title"])}</span></a></li>')
            blocks.append(f'''<section class="notice-group"><h3>{esc(g)}</h3>
<ul>{''.join(index)}</ul><a class="whole" href="../t/{k}.html">このテーマの本文・出典・質問をまとめて読む →</a></section>''')
        sections.append(f'''<section class="notice-area" id="{slug}"><div class="area-title"><h2>{name}</h2>
<a href="../review/?work=tfd-{slug}">この分野をチェックする →</a></div>{''.join(blocks)}<a class="whole" href="#lookup">索引の先頭へ ↑</a></section>''')
    content=f'''<main class="wrap page"><div class="panel notice-index fire-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">REFERENCE　/　東京消防庁</div>
<h1>消防審査の確認ポイント</h1>
<p>東京消防庁『予防事務審査・検査基準』から、設計・施工で迷いやすい点を{len(fire_topics)}テーマに分けました。設備名、条項、本文中の言葉で探せます。</p>
<div class="ai-find"><label class="search">{i('search')}<input id="noticeFind" type="search" aria-label="消防の記事を検索" placeholder="例　吹出口 感知器、全出力、2.14" maxlength="100"></label><b id="noticeCount" aria-live="polite">{len(fire_links)} 件</b></div>
<div class="notice-nav">{''.join(nav)}</div>
<p id="noticeNone" hidden>見つかりません。検索語を減らすか、別の設備名で試してください。</p>
<div class="bookmarks"><a href="../review/?work=school-air">学校の空調改修</a><a href="../review/?work=shutdown">停電・切替工事</a><a href="../review/?work=ceiling">天井・間仕切り改修</a></div>
<p class="notice-tip">東京消防庁管内の取扱いです。◆は行政指導事項で、法令上の義務とは区別してください。記事は抜粋した論点の解説です。適用時点や特例の可否は原典と所轄で確認してください。</p>
<details class="fire-info"><summary>参照した版と原典の開き方</summary><p>Ⅰは2026年7月13日、Ⅱ・Ⅲは2026年3月16日現在の掲載版を参照。各記事の「原典・参照箇所」から閲覧できます。先頭が開いた場合は、参照欄のPDF頁をビューアに入力してください。本文頁は紙面に印字された番号です。</p>
<div class="bookmarks">{anchor(fire_source,'東京消防庁の公式目次')}<a href="../n/t07.html">◆印の読み方</a><a href="../notices/">告示索引</a></div></details>
{''.join(sections)}</div></main>'''
    return htmlpage(content,title='消防審査の確認ポイント　東京消防庁の予防事務審査・検査基準',prefix='../')


shelves=[
 ('fire','消防・東京','消防審査基準','東京消防庁の審査基準から　非常電源','第4章第2節 第3「非常電源」のうち、高圧受電で変圧器を共用する場合など。図番号ごとに接続方法を照合します。◆印は同庁の行政指導事項です。管轄、認定図書、消防用設備の種別を先に確認してください。'),
 ('design','設計基準','設計基準','建築設備設計基準　令和9年版','国土交通省の公開本文を参照。一般的な事務庁舎で延べ面積がおおむね1万㎡以下の施設の実施設計を想定しています。学校や改修への適用は特記や設計委託の採用版を確認してください。計算式・数表を収めた別資料は対象外です。'),
 ('tokyo','東京都','東京都指針','東京都の調達方針・都有施設の省エネ','環境物品等調達方針（公共工事）令和8年度、都有施設の省エネに関する方針、ZEB化の手引きなど。調達の条件、施設ごとの目標、手引きの設計例を分けて読んでください。'),
 ('national','国の指針','国の指針','国の指針・制度と導入事例','資源エネルギー庁の特例需要場所の要件、文部科学省の体育館の事例、国土交通省等の業務継続・浸水対策を扱います。導入事例の仕様や運転時間は、別の施設に一律に当てはめられません。')]
def guide_page():
    nav=[]; sections=[]; count=0
    for slug,label,kind,name,desc in shelves:
        items=[x for x in base if x['kind']==kind]
        count+=len(items)
        nav.append(f'<a href="#{slug}">{label}<b>{len(items)}</b></a>')
        blocks=[]
        for g in dict.fromkeys(x['group'] for x in items):
            rows=''.join(f'<li><a href="../n/{x["id"]}.html"><small>{x["id"].upper()}</small><span>{esc(x["title"])}</span></a></li>' for x in items if x['group']==g)
            blocks.append(f'<section class="notice-group"><h3>{esc(g)}</h3><ul>{rows}</ul><a class="whole" href="../t/{topics[g]}.html">このテーマの本文・出典・質問をまとめて読む →</a></section>')
        direct=''
        if slug=='fire':
            direct=f'<div class="bookmarks"><a href="../fire/">消防審査の索引へ（全{len(fire_links)}件） →</a><a href="../n/r10.html">専用型・共用型の違いを消防庁告示第7号から確認 →</a></div>'
        if slug=='design':
            direct='<div class="bookmarks">'+anchor('https://www.mlit.go.jp/gobuild/content/002049379.pdf','設計基準の本文（全31ページ）')+anchor('https://www.mlit.go.jp/gobuild/content/002049380.pdf','対象施設・概要')+'</div>'
        sections.append(f'''<section id="{slug}"><div class="area-title"><h2>{esc(name)}</h2><a href="#lookup">索引へ ↑</a></div>
<p class="notice-tip">{esc(desc)}</p>{direct}{''.join(blocks)}</section>''')
    changes=[
      ('2026.12.07','公表資料の日付','建築設備設計基準　令和9年版','国営設第107号。進相コンデンサの設置条件をはじめ、設計に用いる版を委託特記と照合。発注日や年度だけで一斉に切り替えない。','g01'),
      ('2026.03.31','経過措置の判定日','外部雷保護と旧規格の適用','平成12年建設省告示第1425号を令和6年国土交通省告示第151号で改正。旧規格によれる経過措置は対象建築物の工事着手日で判断。避雷設備単体の着手日と区別する。','l01'),
      ('2025.07.04','改正施行','耐火二層管の区画貫通','令和7年国土交通省告示第509号で平成12年建設省告示第1422号の第二に基準を追加。内管と外管の組合せ、区画前後の施工範囲を照合。','f07'),
      ('2025.04.01','改正施行','外部雷保護の規格移行','平成12年建設省告示第1425号の改正でJIS Z 9290-3の2019年版へ。既存の屋上設備を更新するときは経過措置と既存部分への適用を確認。','l02')]
    history=''.join(f'<div class="notice-group"><div class="dateline">{date}　{key}</div><h3>{title}</h3><p>{note}</p><a class="whole" href="../n/{ident}.html">{ident.upper()}　判断条件・出典 →</a></div>' for date,key,title,note,ident in changes)
    body=f'''<main class="wrap page"><div class="panel notice-index" id="lookup">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">REFERENCE　/　設計・審査</div>
<h1>方針・指針と設計基準</h1><p>図面の疑問から原典の章・節や表へ。{count}件を、発行元と目的で整理しました。</p>
<div class="notice-nav">{''.join(nav)}</div>
<div class="bookmarks"><a href="#changes">改定履歴・経過措置</a><a href="../review/">工事別チェック</a><a href="../notices/">告示索引</a></div>
{''.join(sections)}
<section id="changes"><div class="area-title"><h2>改定履歴・経過措置</h2><a href="#lookup">索引へ ↑</a></div>
<p class="notice-tip">収録記事に関係する主な日付を抜粋。文書の日付、施行日、経過措置の期限を区別しています。最終確認日 2026.12.26</p>{history}</section></div></main>'''
    return htmlpage(body,title='方針・指針と設計基準　東京都・国・東京消防庁',prefix='../')

worksets=[
 ('power','受変電・変圧器','z01 g03 g01 g02 j01 j02 g10 g11 g12 g04 g05 e19 e01 j06 j07'),
 ('fire','非常電源・共用','r01 r10 t01 t02 t03 t04 t05 t06 r07 r11 t07 t08'),
 ('ghp','GHP・個別空調','g03 g22 z05 z06 z08 m03 m04 m05 j08 j09 j10 g14 j14 h01 h04 g23'),
 ('air','エアハン・換気','g14 j10 j11 j12 j13 g15 g16 h21 g17 j14 v01 v05'),
 ('wire','幹線・配線配管','g22 g09 z05 z06 z07 z08 g19 g20 k01 k02 k03 k04 k05 k06 k07 k08'),
 ('firestop','防火区画・貫通','f01 f02 f03 f04 f05 f06 f07 f08 f09 f10 f11 h19 h20 h21 h22 h23 h24 g17'),
 ('outside','構内電路・掘削','g06 g07 g08 g09 d01 d02 z09 z10 d04 d06 d07 d09 d12 d16 d17 d18 d19 g13'),
 ('roof','屋上・雷保護','l01 l02 l03 l04 l05 g23 k04 m06 h05'),
 ('gym','避難所・体育館','y01 y02 y03 y04 y05 y06 y07 g03 g09 g14'),
 ('tokyo','都の調達・省エネ','b01 b02 b03 b04 b05 b06 b07 b08 b09 b10 b11 b12 b13 b14 b15 b16 b17'),
 ('flood','浸水・止水','y12 y13 y14 y15 y16 g07 g11'),
 ('bcp','業務継続・電源','y08 y09 y10 y11 g05 y13 y16')]
worksets.extend(renov_sets)
worksets.extend(row for row in electric_sets if not row[0].startswith('spec-'))
fire_worksets=[
 ('school-air','学校の空調改修','c101 c103 c105 t127 t128 t129 t130 t131 a101 a102 a103 a111 a136 v114 v127 v137 v140 c109 c117 t109'),
 ('shutdown','停電・電源切替','c103 t106 a109 a120 a123 a124 a133 a135 a136 v126 v129 t155'),
 ('ceiling','天井・間仕切り','t155 a104 a107 a108 a113 v109 v116 v117 v121 v132 v136 v137 v138 v139 v140 v141 v142 v143')]
fire_worksets.extend(('tfd-'+slug,name,' '.join(x['id'] for x in fire_articles(leads))) for slug,name,leads in fire_areas)
assert set(x['id'] for x in fire_additions)<=set(k for _,_,ids in fire_worksets for k in ids.split())
def review_page():
    options=[]; tasks={}
    for key,label,numbers in worksets+fire_worksets+case_sets+spec_sets:
        options.append(f'<label><input type="checkbox" name="work" value="{key}">{esc(label)}</label>')
        for number in numbers.split():tasks.setdefault(number,[]).append(key)
    lines=[]
    for ident,work in tasks.items():
        x=by_id[ident]
        context=(spec_books[ident[:2]][0]+' '+spec_books[ident[:2]][2]) if ident in spec_ids else x['kind']
        lines.append(f'''<li data-works="{' '.join(work)}" data-tags="{esc(" ".join(x["tags"]))}" data-label="{ident.upper()}">
<label><input type="checkbox" aria-label="{ident.upper()} 確認済み"><span><small>{ident.upper()}　{esc(context)}　／　{x['phase']}</small><strong>{esc(x['title'])}</strong></span></label>
<p>{esc(x['ask'])}</p><a href="../n/{ident}.html" target="_blank" rel="noopener noreferrer">解説と出典を開く {i("go")}</a></li>''')
    content=f'''<main class="wrap page"><div class="panel notice-index" id="review">
<a class="back" href="../index.html#all">← 記事一覧</a><div class="kicker">CHECKLIST　/　設計・施工</div>
<h1>工事別チェック</h1>{air_entry('../')}<p>条件を組み合わせて、関連する図面や数量表の確認項目を選びます。同じ項目は一度だけ表示します。</p>
<noscript>自動で絞り込むにはJavaScriptを有効にしてください。下に全項目を掲載しています。</noscript>
<fieldset class="work-options"><legend>該当する工事・条件を選択</legend>{"".join(options[:len(worksets)])}</fieldset>
<fieldset class="work-options"><legend>標準仕様書から選ぶ</legend>{"".join(options[-len(spec_sets):])}</fieldset>
<p class="notice-tip">都と国の条件は、今回の採用図書に合わせて選んでください。<a href="../specs/">仕様書・版・条項から探す →</a></p>
<fieldset class="work-options fire-options"><legend>東京消防庁の審査基準から選ぶ</legend>{"".join(options[len(worksets):len(worksets)+len(fire_worksets)])}</fieldset>
<fieldset class="work-options"><legend>監査・事故事例から選ぶ</legend>{"".join(options[-len(case_sets)-len(spec_sets):-len(spec_sets)])}</fieldset>
<div class="check-tools"><select id="focus" aria-label="確認の観点"><option value="">すべての観点</option><option>既存遡及</option><option>既設流用</option><option>設計計算</option><option>許容電流</option><option>工事区分</option><option>消防通知</option><option>電力協議</option><option>学校施設</option><option>設計変更</option><option>工種間調整</option><option>電気設備工事</option><option>停復電</option><option>数量積算</option><option>電技解釈</option><option>標準仕様書</option><option>東京都</option><option>国交省</option><option>告示</option><option>方針指針</option><option>東京消防庁</option><option>行政指導</option><option>工事監査</option><option>会計検査</option><option>事故事例</option></select>
<button class="bt" id="workClear">選択解除</button><button class="bt" id="workShare">条件のURLをコピー</button></div>
<p class="notice-tip">候補の中から適用条件に合うものを確認してください。チェックはこの画面だけで有効です。共有URLには工事条件と観点のみ含まれ、確認状況は含まれません。</p>
<div class="check-results"><b id="progress" role="status"></b><div class="check-tools"><button class="bt primary" id="askFive">未確認の先頭5件をコピー</button><button class="bt" id="askAll">未確認を全件コピー</button><button class="bt printer">印刷</button></div></div>
<p id="workNote" class="notice-tip">コピーするとAIへの質問と記事URLが入ります。図面やファイルの送信はありません。確認済みの印は適合判定を意味しません。</p>
<ul id="tasks">{''.join(lines)}</ul><div class="bookmarks"><a href="#review">条件を変更 ↑</a><a href="../cases/">監査・事故の索引</a><a href="../fire/">消防審査の索引</a><a href="../guides/">方針・指針</a><a href="../index.html#tag-工種間調整">工種間調整の全記事</a></div>
</div></main>'''
    return htmlpage(content,title='工事別チェック　図面と数量の照合',prefix='../')

# Design coordination sheets share a single editorial source across HTML, plain text and clipboard.
air=json.loads(read('ghp.json'))
air_rows={x['id']:x for x in air['items']}
air_refs=air['sources']
air_groups=air['chapters']
air_fast=[k for k,x in air_rows.items() if x['priority']==1]
air_early=[k for k,x in air_rows.items() if x['priority']<=2]
assert air_fast=='B03 C01 C02 C03 C04 C05 D06 G02 G04 K01'.split()
assert len(air_early)==31 and len(air_rows)==len(air['items'])==110
assert list(air_rows)==[f'{ch}{n:02}' for ch,count in zip('ABCDEFGHIJKL',[6,9,9,12,7,9,12,9,12,6,14,5]) for n in range(1,count+1)]
air_associations={}
for key,x in air_rows.items():
    assert x['priority'] in (1,2,3) and x['title'] and x['output'] and x['check']
    assert all(air_refs[r][1].startswith('https://') for r in x['sources'])
    for a in x['related']:
        assert a in by_id
        air_associations.setdefault(a,key)
air_modes={'':('最優先10件',air_fast),'priority/':('優先31件',air_early),'all/':('全110件',list(air_rows))}
for letter,label in air_groups.items():
    air_modes[letter.lower()+'/']=(letter+'　'+label,[k for k in air_rows if k.startswith(letter)])
air_request='設計担当として、下記の項目を手元の機械図・電気図・計算書・積算資料で照合してください。要約だけで終えず、修正する図番と内訳行、設計案、他分野と詰める条件を具体的に示してください。'
air_rules=[
'利用が許可された資料だけを参照し、原本は編集しない。ファイル名・版・読めた図番とPDFページ、シート・範囲、不足と判読不能箇所を示す。図面の選択印・線種・桁・単位を確認し、画像からの推測や未読範囲の判定はしない。',
'出力は「番号｜判定｜棟・階・室・機器・回路｜根拠の図番・位置と比較先の図番／内訳行｜現状→修正案・差分｜影響｜反映先・協議先」。判定は整合／不一致／要照会／未確認／対象外。整合には根拠、対象外には理由を付け、資料不足は未確認とする。',
'不明な単価・距離・需要率は補わない。計算には出典・入力値・式・単位を添える。法令、技術基準の適合例、採用仕様、機種条件、設計提案を分ける。適用版・地域・条項・特記を確認し、未確認の根拠は保留する。',
'設計で確定すべき仕様・費用と施工時に調整できる点を分ける。時間が限られたら重大な不一致を先に出し、未処理番号と次の開始点を残す。続きは変更分と未確認分から。部分確認だけで設計全体の成立を判断しない。']
air_tables=[
'機器・回路表　棟階室＋機器番号＋枝番で1台1行。新旧区分、機械図、冷媒系統、電源仕様、盤・回路、線種・長さ、機側開閉器、接地、制御先、工事区分と内訳行を対応付ける。共用回路は回路番号でまとめる。',
'電源経路表　単線結線図の電源から負荷まで1区間1行。相線式、電圧、電流、遮断器、補正後許容電流、電圧降下、短絡電流と余裕を記す。',
'数量差分表　工種・棟階・施工区分・品名・規格・単位ごとに「図面再拾い／設計拾い／内訳／見積」の4列と差を記入。機器・回路・費目を双方向に照合する。',
'全体を確認した段階で、受電余力、室内外の給電、換気・安全連動、費用計上の4点を成立／不成立／保留に分ける。修正した図書は変更先まで再照合する。']
air_scope='★は設計上の優先度を示し、法的義務の有無は個別に判断する。各項目は該当する方式・用途に限って使う。都電・都機は東京都の電気設備工事・機械設備工事標準仕様書（令和8年版）。採用版・特記と所管を確認する。'
def air_page(mode,label,keys):
    prefix='../../' if mode else '../'
    dest=out/'ghp'/mode
    dest.mkdir(parents=True,exist_ok=True)
    url=site+'ghp/'+mode
    homeurl=prefix+'ghp/'
    h='GHP空調更新の設計照合'
    full=h+'　'+label
    if len(mode)==2:full+=f'（{len(keys)}件）'
    nav='';chapnav=''
    for way,(name,ids) in air_modes.items():
        active=' aria-current="page"' if way==mode else ''
        target=homeurl+way
        if len(way)!=2:
            nav+=f'<a href="{target}"{active}>{esc(name)}</a>'
        else:
            ch=way[0].upper()
            chapnav+=f'<a href="{target}"{active}><b>{ch}</b>{esc(air_groups[ch])}<small>{len(ids)}</small></a>'
    text=[full,url,'',air_request,air_scope,*air_rules,'',*air_tables,'']
    fragments=[]
    used={}
    last=None
    for k in keys:
        x=air_rows[k]
        ch=k[0]
        if last!=ch and len(keys)>10:
            fragments.append(f'<h2 class="airsection">{ch}　{esc(air_groups[ch])}</h2>')
            text.append(ch+'　'+air_groups[ch])
        last=ch
        marks=['','★ 最優先','★ 優先',''][x['priority']]
        links=[]
        for r in x['sources']:
            name,href=air_refs[r]
            used[r]=name+'　'+href
            links.append(anchor(href,'原典　'+name))
        for a in x['related']:
            links.append(f'<a href="{prefix}n/{a}.html">解説　{esc(by_id[a]["title"])}</a>')
        info='<details class="airsources"><summary>参照資料・関連解説</summary>'+''.join(links)+'</details>' if links else ''
        badge=f'<span>{marks}</span>' if marks else ''
        text.extend([k+'　'+(marks+'　' if marks else '')+x['title'],x['check'],'反映先例　'+x['output'],''])
        fragments.append(f'''<article class="airrow" id="{k}"><div class="airline"><a href="#{k}" aria-label="{k}へのリンク">{k}</a>{badge}</div>
<h3>{esc(x['title'])}</h3><p>{esc(x['check'])}</p><div class="airout"><b>反映先例</b>　{esc(x["output"])}</div>{info}</article>''')
    if used:text.extend(['参照資料（項目別の対応はウェブ版）',*used.values()])
    write(dest/'check.txt','\n'.join(text).rstrip()+'\n')
    def paras(ss):return ''.join('<p>'+esc(s)+'</p>' for s in ss)
    content=f'''<main class="wrap airpage">
<div class="airintro">
<a href="{prefix}review/" class="back">← 工事別チェック</a>
<div class="airk">設計者向け　／　電気・機械・積算</div>
<h1>{h}</h1>
<p>ガスヒートポンプ（GHP）の更新設計で、機械図・電気図・計算書と積算を突き合わせます。全110件のうち優先は31件。まず10件で、設計変更につながる疑問を拾います。</p>
<div class="airnav">{nav}<a href="#chapters">章別に選ぶ ↓</a></div>
</div>
<section class="airdesk" data-url="{url}"><div class="airtitle"><h2>{esc(label)}</h2><span>このページは{len(keys)}件</span></div>
<div class="airtools"><button class="bt primary" id="airAsk">{i("link")}URLと依頼文をコピー</button><button class="bt" id="airCopy">本文と依頼文をコピー</button><a class="bt" href="check.txt">テキスト版</a><button class="bt printer">印刷</button></div>
<div class="airtools airpart"><span>5件ずつ渡す</span><button class="bt" id="airPrev" disabled>前へ</button><button class="bt" id="airBatch" aria-live="polite">先頭をコピー</button><button class="bt" id="airNext" disabled>次へ</button></div>
<details class="airguide"><summary>AIへの依頼文・照合表の作り方</summary><div class="airrequest">{paras([air_request,*air_rules])}</div><h3>必要な表と最終判定</h3>{paras(air_tables)}</details>
<p class="airscope">{esc(air_scope)}</p></section>
<div class="airlist">{''.join(fragments)}</div>
<section class="airchap" id="chapters"><h2>章別に選ぶ</h2><p>各章は単独で開けます。数字は項目数です。</p><div>{chapnav}</div></section>
<div class="airnav">{nav}</div>
<p class="airfoot">技術手帳の設計照合例です。適用条件は原典・設計条件と照合してください。<a href="{prefix}specs/">標準仕様書の索引</a>　<a href="{prefix}ai/">AIと使う</a></p></main>'''
    write(dest/'index.html',htmlpage(content,title=full,prefix=prefix))
for way,(name,ids) in air_modes.items():air_page(way,name,ids)


for f in (out/'t').glob('*.html'):
 if f.stem not in topics.values():raise ValueError(f'旧テーマページを確認してください {f}')
for f in (out/'n').glob('*.html'):
 if f.stem not in [x['id'] for x in data]:raise ValueError(f'旧記事ページを確認してください {f}')
for name in ['style.css','app.js','equipment.svg']:shutil.copyfile(root/name,out/name)
for name in ['renovation','ampacity','electric','n','t','ai','notices','guides','review','fire','cases','specs']:(out/name).mkdir(exist_ok=True)
write(out/'.nojekyll','')
write(out/'electric'/'index.html',electric_page())
write(out/'renovation'/'index.html',renovation_page())
write(out/'ampacity'/'index.html',ampacity_page())
write(out/'index.html',home(False))
write(out/'review'/'index.html',review_page())
write(out/'guides'/'index.html',guide_page())
write(out/'notices'/'index.html',notice_page())
write(out/'fire'/'index.html',fire_page())
write(out/'cases'/'index.html',case_page())
write(out/'specs'/'index.html',spec_index())
write(out/'ai'/'index.html',htmlpage(ai_page(),title='AIと使う',prefix='../',ai=True))
lines=['# 技術手帳','','> 技術の基礎や仕様の細則を具体例と出典で解説する非公式の個人サイト。','', 'テーマのページに記事の全文と参照資料があります。法令・契約条件・製品例は適用範囲が異なります。','', f'- [改修設計の手引き]({site}renovation/)　{len(renov_heads)}テーマ・{len(renovation)}記事。建築・消防の既存遡及、既設流用、短絡計算、機電の工事区分、供給協議、学校、積算と設計変更。', f'- [ケーブルの許容電流表を探す]({site}ampacity/)　メーカー資料の参照先と適用条件。', f'- [電気設備工事の設計と積算]({site}electric/)　{len(electric_heads)}テーマ・{len(electric)}記事。電技解釈、数量積算、国の改修、東京都と国の電気工事。各テーマに出典と設計照合例。', f'- [GHP空調更新の設計照合・最優先10件]({site}ghp/)　設計者向け。機械図と電気図・計算書・積算の相互照合。', f'- [優先31件]({site}ghp/priority/) ／ [全110件]({site}ghp/all/) ／ [テキスト版]({site}ghp/all/check.txt)', f'- [標準仕様書から探す]({site}specs/)',f'- [方針・指針と設計基準]({site}guides/)　建築設備設計基準、東京都、東京消防庁、国の指針と改定履歴。',f'- [工事監査・会計検査・事故事例]({site}cases/)　公表された経緯と技術手帳の確認例を分けて掲載しています。当時の適用条件や推定原因を他の案件にそのまま当てはめないでください。',f'- [消防審査の索引]({site}fire/)　東京消防庁の予防事務審査・検査基準。Ⅰは2026-07-13、Ⅱ・Ⅲは2026-03-16現在。管轄と適用時点を確認し、◆印の行政指導を法令上の義務と区別してください。',f'- [工事別チェック]({site}review/)　条件別の照合項目、解説へのリンク。', f'- [告示索引]({site}notices/)　告示番号・発出元・分野から各記事と参照先を探せます。','', '## テーマ別の本文と出典','']
lines[4:4] = [f'- [全文の保存と読み取り確認]({site}start/)', f'- [技術手帳の全記事・出典・GHP設計照合（TXT）]({site}llms-full.txt)', '']
for g in groups:
    ids='、'.join(dict.fromkeys(n for x in members(g) for n in notice_numbers(x)))
    lines.append(f'- [{g}]({site}t/{topics[g]}.html) — '+ ' ／ '.join(x['title'] for x in members(g))+('　【'+ids+'】' if ids else ''))
lines+=['','## 案内','',f'- [AIと使う]({site}ai/)',f'- [技術手帳]({site})']
write(out/'llms.txt','\n'.join(lines)+'\n')
for x in data:write(out/'n'/(x['id']+'.html'),article(x))
for g in groups:write(out/'t'/(topics[g]+'.html'),topic(g))
publish(out,site,data,topics,worksets+fire_worksets+case_sets+spec_sets,inner,air_modes,len(air_rows))
print('Articles:',len(data),'Topics:',len(groups))
