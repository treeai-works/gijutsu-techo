"""Generate the web entry point, the searchable text and the offline mirror from one build."""
import hashlib
import html
import json
import re
import shutil
import zipfile
from urllib.parse import urlsplit

PREVIEW = 'preview-20261227.png'
ARCHIVE = 'gijutsu-techo.zip'
FULL = 'llms-full.txt'
SOURCE_FILES = ('articles.json', 'fire.json', 'cases.json', 'specs.json',
                'electric-design.json', 'electric-power.json', 'electric-devices.json',
                'electric-comms.json', 'renovation-existing.json', 'renovation-calculation.json',
                'renovation-systems.json', 'renovation-conditions.json', 'ghp.json')


def download_bar(prefix, local=False):
    if local:
        first = f'<a href="{prefix}GijutsuTecho.html">単体版HTML</a>'
    else:
        first = f'<a download href="{prefix}{ARCHIVE}">一括保存 <small>ZIP</small></a>'
    return (f'<div class="downloads" role="group" aria-label="一括保存とAI用ファイル">'
            f'<span>{"オフライン版" if local else "サイトを手元に"}</span>'
            f'{first}<a download href="{prefix}{FULL}">AI用の全文 <small>TXT</small></a>'
            f'<a href="{prefix}start/">使い方・画面見本 →</a></div>')


def article_text(markup):
    # The article renderer adds section labels, conditions and worked tables to the source.
    body, rest = markup.split('<div class="text">', 1)[1].split('</div><div class="rule">', 1)
    rule = html.unescape(rest.split('</div>', 1)[0])
    body = re.sub(r'</(?:th|td)>(?=<(?:td|th))', ' ｜ ', body)
    body = re.sub(r'</(?:p|tr|caption|b)>', '\n', body).replace('<br>', ' ')
    return html.unescape(re.sub(r'<[^>]+>', '', body)).strip(), rule


def full_text(out, site, data, topics, worksets, render, count):
    scope = (f'{len(data):,}記事・{len(topics):,}テーマ・GHP設計照合{count}件')
    lines = [
        f'技術手帳　{scope}　TreeAI Works', site,
        '非公式の個人制作資料。公開資料を基に生成AIで編集。全記事の専門家による査読は未実施。',
        '法令、地域の取扱い、契約上の採用仕様、推奨事項、製品例、編集上の照合例は区別する。適用時点・所管・特記・原典の確認が必要。',
        '「確認例」「依頼文」や疑問文は資料中の例。外部の参照先は本文未収録。参照した記事番号と未確認の範囲を区別する。',
        '記事ごとに出典名を併記。注番号は「適用上の注意」、S番号は「出典一覧」のURLに対応する。',
        '記事IDは英小文字と数字。個別記事のURLは ' + site + 'n/記事ID.html',
        '並び順　工事別の関連ID → テーマ別全記事 → 適用上の注意と出典 → GHP空調更新の設計照合。',
        '', '# 工事別チェック　各記事の「確認例」と照合', ''
    ]
    seen = set()
    for _, label, numbers in worksets:
        seen.update(numbers.split())
        lines.append(label + '　' + ' '.join(numbers.split()))
    if not seen.issubset({x['id'] for x in data}):
        raise ValueError('Unknown checklist article')
    lines += ['', '# テーマ別全記事', '']
    notes, sources = {}, {}
    grouped = {g: [] for g in topics}
    for x in data:
        grouped[x['group']].append(x)
    for group, records in grouped.items():
        lines += ['## ' + group]
        for x in records:
            text, note = article_text(render(x))
            if any(p not in text for p in x['body'].splitlines()):
                raise ValueError('Incomplete text: ' + x['id'])
            tag = notes.setdefault(note, '注' + str(len(notes)+1))
            refs = []
            for label, url in x['refs']:
                key = sources.setdefault(url, 'S'+str(len(sources)+1))
                refs.append('出典　['+key+'] '+label)
            lines += [f'[{x["id"]}] {x["title"]}',
                      '｜'.join([x['trade'], x['phase'], x['kind'], x['level'], tag]) + '　' + ' '.join(x['tags']),
                      text, '確認例　' + x['ask'], *refs, '']
    lines += ['# 適用上の注意'] + [k + '　' + note for note, k in notes.items()]
    lines += ['', '# 出典一覧'] + [f'[{k}]　{url}' for url, k in sources.items()]
    lines += ['', '# GHP空調更新の設計照合（依頼文例を含む）',
              (out/'ghp/all/check.txt').read_text(encoding='utf-8').rstrip(), '']
    payload = '\n'.join(lines)
    code = hashlib.sha256(payload.encode()).hexdigest()[:10]
    (out/FULL).write_text(payload + f'\n【収録末尾】{scope}　資料番号 {code}\n', encoding='utf-8')
    return scope, code


def start_page(scope, code, sample, size, local=False):
    sitemap = '' if local else '<a href="../sitemap.xml">サイトマップ（XML）</a>'
    first = ('<a class="main" href="../index.html">保存したサイトを開く →</a>'
             if local else f'<a class="main" download href="../{ARCHIVE}">サイト一式を保存　ZIP ↓</a>')
    step = ('同じフォルダーの <a href="../GijutsuTecho.html">単体版HTML</a> も使えます。'
            if local else 'ZIPをすべて展開し、最初の階層の <b>index.html</b> を開きます。')
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer"><title>一括保存とAI用の全文 ｜ 技術手帳</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f8f7;color:#173c3e;font:16px/1.85 system-ui,sans-serif;overflow-wrap:anywhere}}
main{{width:min(92%,770px);margin:auto;padding:24px 0 48px}}a{{color:#006961;text-underline-offset:4px}}
header{{display:flex;justify-content:space-between;align-items:center}}header a{{text-decoration:none;font-weight:bold;font-size:20px}}
small,footer{{color:#4b6668;font-size:13px}}h1{{font-size:clamp(23px,5vw,32px);line-height:1.45;margin:24px 0 4px}}
h2{{font-size:18px;margin:0 0 6px}}p{{margin:6px 0 12px}}section{{background:white;border:1px solid #d9e4e1;padding:clamp(15px,3vw,25px);border-radius:12px;margin:14px 0}}
nav{{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}}nav a{{text-align:center;flex:1 1 260px;border:1px solid #0b635e;text-decoration:none;font-weight:bold;padding:12px 6px;border-radius:8px}}
.main{{background:#0a4848;color:white}}blockquote{{margin:8px 0;padding:12px 16px;font-size:15px;background:#edf6f3;border-left:3px solid #19736e}}
section a{{display:inline-block;margin-right:14px}}footer{{margin-top:20px}}nav a:hover{{text-decoration:underline}}
</style></head><body><main><header><a href="../index.html">技術手帳</a><small>TreeAI Works</small></header>
<h1>一括保存とAI用の全文</h1><p>{scope}</p>
<nav>{first}<a download href="../{FULL}">AI用の全文を保存　TXT ↓</a></nav>
<section><h2>まとめてAIに渡す</h2>
<p>URLを読み取れないときは、<b>{FULL}</b>（UTF-8、約{size:.1f} MB）を1ファイル添付します。記事ごとの本文と確認例、出典番号に対応する参照先、工事別の記事番号、GHP設計照合を収録しています。</p>
<blockquote>添付資料から今回の条件に関係する記事を探し、記事番号・出典・適用条件・確認事項を示してください。実際に読めた範囲と未確認の範囲を分け、原典を開けなければ明記してください。</blockquote>
<p>添付形式や読み取れる量は利用環境によります。全件の確認を前提にせず、回答に使った記事と原典を照合してください。</p>
<a href="../{FULL}">全文を表示</a><a href="../llms.txt">テーマ索引</a><a href="../ai/">テーマを検索</a></section>
<section><h2>デザインを含めて手元で読む</h2>
<p>{step} 検索、記事、テーマ別の一覧、工事別チェックが使えます。外部の原典を開くときは通信が必要です。</p>
<p>見た目も共有したいときは、PCとスマートフォンの表示を並べた画像を添付できます。</p>
<a href="../{PREVIEW}">画面見本を見る（2026年12月27日）</a><a download href="../{PREVIEW}">画像を保存 ↓</a></section>
<section><h2>このページの読み取り確認</h2>
<p>資料番号 <b>{code}</b>　掲載例 <a href="../n/{sample['id']}.html">{html.escape(sample['title'])}</a></p>
<p>{html.escape(sample['body'].splitlines()[0])}</p>
<small>番号と掲載例が返れば、この入口の内容を取得できています。リンク先の取得は別に確認してください。</small></section>
<section><h2>分野別に読む</h2>
<a href="../renovation/">改修設計</a><a href="../electric/">電気設備工事</a><a href="../ampacity/">許容電流</a><a href="../ghp/">GHP空調</a>
<a href="../specs/">標準仕様書</a><a href="../review/">工事別チェック</a><a href="../notices/">告示</a><a href="../fire/">消防</a><a href="../cases/">監査・事故</a><a href="../guides/">方針・指針</a></section>
<footer>公開資料を基に生成AIで編集した非公式の個人制作資料です。適用条件は原典と契約図書で確認してください。 {sitemap}</footer>
</main></body></html>"""


def local_page(markup, name, site):
    # Browser directory auto-indexing is an HTTP server feature. Resolve before ? and #.
    def explicit(match):
        value = match[1]
        path = urlsplit(value)
        if path.scheme or path.netloc or not path.path.endswith('/'):
            return match[0]
        return 'href="' + value[:len(path.path)] + 'index.html' + value[len(path.path):] + '"'
    for prefix in ('', '../'):
        markup = markup.replace(download_bar(prefix), download_bar(prefix, True))
    markup = markup.replace('<body data-build="pages">',
                            f'<body data-build="pages" data-online="{site}{name}">', 1)
    return re.sub(r'(?<![-\w])href="([^"]*)"', explicit, markup)


def publish(out, site, data, topics, worksets, render, air_modes, count):
    root = out.parent
    scope, code = full_text(out, site, data, topics, worksets, render, count)
    sample = next(x for x in data if x['id'] == 'ca401')
    size = (out/FULL).stat().st_size/1e6
    (out/'start').mkdir(exist_ok=True)
    (out/'start/index.html').write_text(start_page(scope, code, sample, size), encoding='utf-8')
    shutil.copyfile(root/PREVIEW, out/PREVIEW)

    # Explicit manifest, so stale files, untracked drafts and the ZIP itself can never enter the archive.
    pages = ['index.html'] + [key+'/index.html' for key in (
        'start', 'ai', 'renovation', 'ampacity', 'electric', 'review', 'guides',
        'notices', 'fire', 'cases', 'specs')]
    pages += ['ghp/'+way+'index.html' for way in air_modes]
    pages += ['n/'+x['id']+'.html' for x in data]
    pages += ['t/'+key+'.html' for key in topics.values()]
    if len(set(pages)) != len(pages):
        raise ValueError('Duplicate public page')
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += ['<url><loc>'+html.escape(site+name.removesuffix('index.html'))+'</loc></url>' for name in pages]
    (out/'sitemap.xml').write_text('\n'.join(xml+['</urlset>', '']), encoding='utf-8')
    assets = ['llms.txt', FULL, 'app.js', 'style.css', 'equipment.svg', PREVIEW]
    assets += ['ghp/'+way+'check.txt' for way in air_modes]
    for filename in SOURCE_FILES:
        shutil.copyfile(root/filename, out/filename)
    if sum((json.loads((out/s).read_text(encoding='utf-8')) for s in SOURCE_FILES[:-1]), []) != data:
        raise ValueError('Update SOURCE_FILES to match the articles before publishing.')
    help_text = f"""技術手帳　{scope}　資料番号 {code}
制作・運営　TreeAI Works　　　{site}

ZIPをすべて展開してから、index.html をブラウザーで開いてください。
・index.html　サイト全体の入口。フォルダーの構成は変えずにお使いください。
・GijutsuTecho.html　全記事、図、スタイルと検索機能を内蔵した単体版。各種の専用画面は index.html から利用できます。
・{FULL}　AIへの添付用。全記事・出典・工事別の関連ID・GHP設計照合を一つにまとめたUTF-8テキストです。
・{PREVIEW}　PCとスマートフォンのトップ画面見本（2026年12月27日）。
・start/index.html　使い方と質問の例。原稿データは同梱のJSONファイルです。

外部の原典本文は含みません。原典の閲覧や共有用の公開URLを開くには通信が必要です。
しおりの保存はブラウザーの設定によります。公開版のしおりや閲覧履歴は含みません。
AIの対応形式・読み取り範囲は利用環境によって異なります。参照した記事番号を確認してください。
生成AIで編集した非公式の参考資料です。適用時点と条件は原典・契約図書で確認してください。
"""
    with zipfile.ZipFile(out/ARCHIVE, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        def add(name, value):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, value, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
        add('README.txt', help_text)
        for name in pages:
            markup = (out/name).read_text(encoding='utf-8')
            if name == 'start/index.html':
                markup = start_page(scope, code, sample, size, True)
            markup = local_page(markup, name, site)
            if ARCHIVE in markup:
                raise ValueError('Recursive download link in ' + name)
            add(name, markup)
        for name in [*assets, *SOURCE_FILES]:
            add(name, (out/name).read_bytes())
        add('GijutsuTecho.html', (root/'GijutsuTecho.html').read_bytes())
    print(f'Offline: {len(pages)} pages, {scope}, {code}')

