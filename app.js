'use strict';
(()=>{
const one=(k,el=document)=>el.querySelector(k), all=(k,el=document)=>Array.from(el.querySelectorAll(k));
const main=one('#list'), key='gijutsu-techo.v1.pins';
let toastTimer,storeOK=true,marks=new Set(),level='すべて',category='すべて',onlyPins=false,byGroup='';
const tags=new Set();
try{marks=new Set(JSON.parse(localStorage.getItem(key)||'[]'))}catch{storeOK=false}
function tell(s){const b=one('#toast');b.hidden=false;b.textContent=s;clearTimeout(toastTimer);toastTimer=setTimeout(()=>b.hidden=true,2600)}
function updateMarks(){
 all('.pin').forEach(el=>{let on=marks.has(el.dataset.id);el.classList.toggle('active',on);el.setAttribute('aria-pressed',on);el.title=on?'しおりから外す':'しおりに追加';el.setAttribute('aria-label',el.title+' '+el.dataset.id.toUpperCase())});
 one('.pinNum').textContent=marks.size;
 one('#saved').classList.toggle('active',onlyPins&&!one('#catalog')?.hidden);
}
const normalize=t=>t.normalize('NFKC').toLowerCase()
 .replace(/(昭|平|令)(\d+)年?(?=建告|消告|国交告)/g,(_,era,y)=>({昭:'昭和',平:'平成',令:'令和'}[era]+y+'年'))
 .replace(/建告(?=第?\d)/g,'建設省告示').replace(/消告(?=第?\d)/g,'消防庁告示').replace(/国交告(?=第?\d)/g,'国土交通省告示')
 .replace(/告示\s*第\s*(?=\d)/g,'告示').replace(/[ァ-ヶ]/g,ch=>String.fromCharCode(ch.charCodeAt(0)-96)).replace(/[・\s−‐ー]/g,'');
const words=['内線規程 内線規定','非常照明 非常用照明','既存遡及 遡及適用','既設流用 既設再使用','トリプレックス CVT','EMCET EMCET/F CET/F','工事区分 機電区分','電線管内 管内布設','短絡電流 短絡計算','工事費負担金 負担金','数量積算 数量拾い 拾い出し','ELV 弱電','電気改修 国改修電気 電気設備改修','地中電線 地中ケーブル','防犯カメラ 監視カメラ','LAN給電 PoE','太陽光 PV','非常用発電機 非常用発電 自家発電機','高圧限流ヒューズ 限流ヒューズ','照明制御 調光制御','インターホン ドアホン','吊りボルト つりボルト 吊ボルト','天井吊形 天井吊り形 天井吊り','ダイアル温度計 ダイヤル温度計','あと施工アンカー 後施工アンカー','都電気 東京都電気設備工事標準仕様書','都機械 東京都機械設備工事標準仕様書','つり 吊り','はつり 斫り','隠ぺい 隠蔽','附属 付属','附属盤 付属盤','振れ止め ふれ止め','ケーブルラック ラック','パルスウェート パルスウェイト','工事事故 事故事例','工事監査 監査事例','会計検査院 会計検査','仮設電気 仮設電源 仮設電力','酸欠 酸素欠乏','あと施工アンカー 後施工アンカー','吹出し口 吹出口 吹き出し口','吸込口 吸込み口 吸い込み口','スプリンクラー SP','自動火災報知設備 自火報 火報','排煙機 排煙ファン','非常放送 放送設備','漏えい同軸ケーブル 漏洩同軸ケーブル LCX','予防事務審査基準 予防事務審査・検査基準','非常電源専用受電設備 非常電源専用受変電設備','方針指針 方針・指針','ブレーカー ブレーカ 遮断器 MCCB','FEP 波付硬質合成樹脂管','HH ハンドホール','MH マンホール','CO2 二酸化炭素','電技解釈 電気設備の技術基準の解釈','FD 防火ダンパー','埋設シート 標識シート','配線配管 配管配線','フロン フロン類','屋外機 室外機','サーモシール サーモラベル 感熱ラベル 感熱表示 温度シール 示温','ELB 漏電遮断器 ELCB','GHP ガスヒートポンプ ガスエンジンヒートポンプ','AHU エアハン エアハンドリングユニット','INV インバータ インバーター','PB プルボックス','自火報 自動火災報知','SPD 避雷器 サージ防護','光ファイバ 光ケーブル','受変電 キュービクル','UPS 無停電電源','トランス 変圧器','火報 自動火災報知','ダンパ ダンパー','絶縁抵抗 メガー','渡り わたり','細則 マイナー 例外','基礎 入門 初心者 基本','情報技術 IT','コンサル向け コンサルタント','メビバイト MiB','kWh 電力量 キロワット時'].map(t=>t.split(' ').map(normalize));
const recs=all('details.entry').map(el=>({el,...el.dataset,tagSet:el.dataset.tags.split(' '),text:normalize([el.dataset.trade,el.dataset.phase,el.dataset.org,el.dataset.layer,el.dataset.tags,el.dataset.level,el.dataset.id,...all('.topic,.cat,.type,.text,.refs,.ask p',el).map(a=>a.textContent)].join(' '))}));
const input=one('#q');
function dataSearch(text){
 const ks=text.trim().split(/[\s　]+/).map(normalize).filter(Boolean);
 return ks.map(k=>[k,...words.filter(group=>group.includes(k)).flat()]);
}
function hit(terms,r){
 return terms.every(keys=>keys[0].startsWith('#')?[...r.tagSet,r.level||''].some(t=>normalize(t)===keys[0].slice(1)):keys.some(k=>r.text.includes(k)));
}
function expandTags(open){
 one('#allTags').setAttribute('aria-expanded',String(open));
 one('#tagpanel').hidden=!open;
}
function render(){
 if(!main)return;
 const terms=dataSearch(input.value),ph=one('#phase').value,org=one('#org').value,layer=one('#layer').value;
 let n=0,stats={},facet={};
 recs.forEach(r=>{
   const match=(!byGroup||r.group===byGroup)&&(!onlyPins||marks.has(r.id))&&(level==='すべて'||r.level===level)&&(!layer||layer===r.layer)&&(!ph||r.phase===ph)&&(!org||r.org.split(' ').includes(org))&&hit(terms,r)&&[...tags].every(t=>r.tagSet.includes(t));
   if(match){stats[r.trade]=(stats[r.trade]||0)+1;stats['すべて']=(stats['すべて']||0)+1}
   const show=match&&(category==='すべて'||category===r.trade);
   r.el.hidden=!show;
   if(show){n++;for(const t of r.tagSet)facet[t]=(facet[t]||0)+1}
 });
 one('#title').textContent=byGroup|| (onlyPins?'しおり':category==='すべて'?'記事一覧':category);
 one('#count').textContent=n+' 件';
 all('.trade').forEach(el=>{el.classList.toggle('active',category===el.dataset.cat);el.setAttribute('aria-pressed',category===el.dataset.cat);one('small',el).textContent=stats[el.dataset.cat]||0});
 all('[data-level-btn]').forEach(el=>{el.classList.toggle('active',el.dataset.levelBtn===level);el.setAttribute('aria-pressed',el.dataset.levelBtn===level)});
 one('.shortcut').replaceChildren();
 const selected=[...tags];
 for(const t of (selected.length?selected:['告示','公共工事','コンサル向け','情報技術'])){
   const el=document.createElement('button');el.className='chip';el.dataset.tag=t;el.textContent='#'+t+(tags.has(t)?' ×':'');one('.shortcut').append(el);
 }
 if(layer){const el=document.createElement('button');el.className='chip';el.id='unlayer';el.textContent=layer+' ×';one('.shortcut').append(el)}
 all('[data-tag]').forEach(el=>{const t=el.dataset.tag;el.setAttribute('aria-pressed',tags.has(t));const sm=one('small',el);if(sm)sm.textContent=facet[t]||0});
 one('#finishTags').textContent=n+' 件を表示';
 one('#trade-m').value=category;
 one('.empty').hidden=!!n;
 one('#emptyTitle').textContent=onlyPins&&!marks.size?'しおりはまだありません':'一致する記事がありません';
 one('#emptyBody').textContent=onlyPins&&!marks.size?'各記事の右上にあるしおりを押すと、ここから読み返せます。':'条件を減らすか、別のキーワードで検索してください。';
 one('#clear').hidden=!(byGroup||ph||org||layer||input.value||category!=='すべて'||level!=='すべて'||onlyPins||tags.size);
 one('#print').disabled=!n;
 one('#saved').classList.toggle('active',onlyPins);
 one('#tools').hidden=!(byGroup||onlyPins)||!n;
 one('#combine').textContent='本文と質問をまとめてコピー（'+n+'件）';
}
function reset(only=false){
 byGroup='';onlyPins=only;category='すべて';level='すべて';tags.clear();
 if(!main)return;input.value='';one('#org').value='';one('#phase').value='';one('#layer').value='';expandTags(false);render()
}
function jump(){main.scrollIntoView({block:'start'})}
function hashIndex(){
 if(!main)return;
 let hash=location.hash.slice(1);
 try{hash=decodeURIComponent(hash)}catch{hash='all'}
 if(hash==='ai'&&!one('#ai')){location.replace(location.protocol==='file:'?'ai/index.html':'ai/');return}
 const extra=['themes','about','sources','ai'].includes(hash);
 if(extra){
  one('#catalog').hidden=true;onlyPins=false;updateMarks();all('.extra').forEach(e=>e.hidden=e.id!==hash);window.scrollTo(0,0);
  document.title=({themes:'テーマ別',about:'サイト案内',sources:'資料一覧',ai:'AIと使う'})[hash]+' ｜ 技術手帳';
 }else{
  all('.extra').forEach(e=>e.hidden=true);one('#catalog').hidden=false;document.title='技術手帳 ｜ 基礎から細則まで、技術者のための知識集';
  if(hash.startsWith('group-')){reset();const r=recs.find(r=>r.id===hash.slice(6));if(r){byGroup=r.group;render();recs.forEach(e=>{if(!e.el.hidden)e.el.open=true});jump()}}
  else if(hash.startsWith('tag-')){reset();const t=hash.slice(4);if(recs.some(r=>r.tagSet.includes(t)))tags.add(t);render();jump()}
  else if(hash==='saved'){reset(true);jump()}
  else if(hash==='all'||hash==='list'||!hash){reset();if(hash==='list')jump();else window.scrollTo(0,0)}
  else{let r=recs.find(r=>r.id===hash);if(r){reset();r.el.open=true;r.el.scrollIntoView({block:'start'})}}
 }
 all('nav a').forEach(a=>a.classList.toggle('current',a.hash==='#'+hash||a.hash==='#all'&&!extra&&hash!=='saved'));
}
function clearHash(){
 if(!main)return;
 const fixed=onlyPins?'saved':byGroup?'group-'+recs.find(r=>r.group===byGroup).id:'';
 try{history.replaceState(null,'',location.href.split('#')[0]+(fixed?'#'+fixed:''))}catch{}
}
function manual(s){let el=one('dialog');one('textarea',el).value=s;el.showModal();one('textarea',el).select()}
async function copy(v){
 try{await navigator.clipboard.writeText(v);tell('コピーしました')}catch{manual(v)}
}
const rules='技術手帳は参考資料です。都・国、工事・改修、採用版と特記を区別し、適用不明の仕様は確認事項にしてください。公表事例と編集上の確認例を分け、過去の指摘や対策を一律の義務としないでください。記事の例と対象の条件を区別し、機種、単位、仕様や版の違いを確認してください。参照できた根拠と、資料不足で未確認の点を分け、数値や条項には出典を付けてください。読めない資料の内容は推測しないでください。';
function request(box){
 const get=k=>one(k,box).textContent.trim();
 return '【'+get('.topic')+'】 '+get('.tags .type')+'\n'+all('.case-head,.text p,.text tr,.text caption',box).map(el=>el.matches('tr')?all('th,td',el).map(t=>t.textContent).join(' ／ '):el.textContent.trim()).join('\n')+'\n'+get('.rule')+'\n照合依頼　'+get('.ask p')+'\n参照　'+all('.refs a',box).map(e=>e.textContent.trim()+' '+e.href).join('\n');
}
// A shared link should never contain the reader's local filesystem path.
const onlinePage=document.body.dataset.online;
function shareLink(href){return new URL(href,onlinePage||location.href).href}
function shareFilters(value){
 const u=new URL(value);
 if(!onlinePage)return u.href;
 const web=new URL(onlinePage);
 web.search=u.search;web.hash=u.hash;return web.href;
}
function getURL(btn){return shareLink(btn.dataset.href)}
function question(btn){
 let subject=btn.dataset.subject;
 let ask=subject?'「'+subject+'」について、ページ内の各記事の要点、適用条件、見落としやすい点を出典とともに整理してください。':one('.ask p',btn.closest('.record')).textContent.trim();
 return getURL(btn)+'\nこのページを読んで、'+ask+'\nURLを開けない場合はその旨を伝え、本文を求めてください。'+rules;
}
document.addEventListener('click',evt=>{
 let btn=evt.target.closest('button,a');if(!btn)return;
 if(btn.classList.contains('pin')){
   evt.preventDefault();let k=btn.dataset.id,on=marks.has(k);if(on)marks.delete(k);else marks.add(k);
   try{localStorage.setItem(key,JSON.stringify([...marks]))}catch{storeOK=false}
   updateMarks();render();tell((on?'しおりを外しました':'しおりに追加しました')+(storeOK?'':'（この画面のみ）'));return;
 }
 if(btn.classList.contains('copyAsk')){copy(rules+'\n\n'+request(btn.closest('.record')));return}
 if(btn.classList.contains('copyUrl')){copy(getURL(btn));return}
 if(btn.classList.contains('copyQuestion')){copy(question(btn));return}
 if(btn.classList.contains('printer')){window.print();return}
 if(btn.id==='topicCopy'){copy(rules+'\n\n'+all('.collection .record').map(request).join('\n\n'));return}
 if(!main)return;
 if(btn.id==='saved'&&onlyPins&&!one('#catalog').hidden){evt.preventDefault();location.hash='all';return}
 if(btn.tagName==='A'&&btn.hash&&btn.hash===location.hash&&btn.href===location.href){evt.preventDefault();hashIndex();return}
 if(btn.hasAttribute('data-key')){reset();input.value=btn.dataset.key;render();clearHash();jump()}
 if(btn.hasAttribute('data-cat')){byGroup='';category=btn.dataset.cat;render();clearHash();jump()}
 if(btn.hasAttribute('data-level-btn')){level=btn.dataset.levelBtn;render();clearHash()}
 if(btn.id==='allTags'){expandTags(one('#tagpanel').hidden)}
 if(btn.id==='finishTags'){expandTags(false);jump();one('#allTags').focus({preventScroll:true})}
 if(btn.hasAttribute('data-tag')){
   const t=btn.dataset.tag;tags.has(t)?tags.delete(t):tags.add(t);
   render();clearHash();
   if(!btn.isConnected)(all('.shortcut .chip').find(el=>el.dataset.tag===t)||one('#allTags')).focus({preventScroll:true});
 }
 if(btn.id==='unselect'){tags.clear();render();clearHash()}
 if(btn.id==='unlayer'){one('#layer').value='';render();clearHash()}
 if(btn.classList.contains('reset')){reset();clearHash();jump()}
 if(btn.id==='combine')copy(rules+'\n\n'+recs.filter(r=>!r.el.hidden).map(r=>request(r.el)).join('\n\n'));
});
let printed=[];
window.addEventListener('beforeprint',()=>{printed=all('details:not([open])').filter(el=>!el.hidden);printed.forEach(el=>el.open=true)});
window.addEventListener('afterprint',()=>{printed.forEach(el=>el.open=false);printed=[]});
one('dialog button').onclick=()=>one('dialog').close();
if(main){
 all('select').forEach(el=>el.onchange=()=>{if(el.id==='trade-m'){byGroup='';category=el.value;}render();clearHash()});
 input.addEventListener('input',()=>{byGroup='';render();clearHash()});
 one('form.lookup').onsubmit=e=>{e.preventDefault();render();input.blur();jump()};
 document.addEventListener('keydown',e=>{if(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName)&&!e.ctrlKey&&!e.metaKey&&!one('#catalog').hidden){e.preventDefault();input.focus();input.select()}});
 window.addEventListener('hashchange',hashIndex);hashIndex();
}
if(one('#noticeFind')){
 const areas=all('.notice-area'), nav=all('.notice-nav a');
 const rows=all('.notice-group li').map(el=>({el,text:normalize(el.textContent+' '+el.dataset.terms),tagSet:el.dataset.terms.split(' ')}));
 one('#noticeFind').oninput=e=>{
   const terms=dataSearch(e.target.value);let count=0;
   for(const row of rows){row.el.hidden=!hit(terms,row);if(!row.el.hidden)count++}
   all('.notice-group').forEach(g=>g.hidden=!one('li:not([hidden])',g));
   areas.forEach((area,i)=>{
     const n=all('li:not([hidden])',area).length;
     area.hidden=nav[i].hidden=!n;one('b',nav[i]).textContent=n;
   });
   one('#noticeCount').textContent=count+' 件';one('#noticeNone').hidden=!!count;
 };
}
if(one('#topicFind')){
 const groups=all('.ai-entry').map(el=>({el,text:normalize(el.textContent+' '+el.dataset.terms),tagSet:el.dataset.terms.split(' ')}));
 one('#topicFind').oninput=e=>{
   const terms=dataSearch(e.target.value);let n=0;
   groups.forEach(r=>{r.el.hidden=!hit(terms,r);if(!r.el.hidden)n++});
   one('#aiCount').textContent=n+'テーマ';one('#aiNone').hidden=!!n;
 }
}

if(one('.ampselect')){
 const panel=one('.ampselect'),wire=one('#wire'),route=one('#route'),info=one('#ampinfo'),cards=all('.ampgrid article');
 const params=new URL(location.href).searchParams;
 for(const el of [wire,route])if([...el.options].some(o=>o.value===params.get(el.id)))el.value=params.get(el.id);
 function showTable(change){
   let count=0;
   for(const c of cards){
     c.hidden=!!((wire.value&&wire.value!==c.dataset.cable)||(route.value&&route.value!==c.dataset.route));
     if(!c.hidden)count++;
   }
   info.textContent=count?count+'件の参照先':route.value==='multi'?'同一管内の複数条は、1条の表の対象外です。':'この組合せに対応する表はここに収録していません。採用製品の布設条件を確認してください。';
   if(change){
     const u=new URL(location.href);u.search='';u.hash='';
     if(wire.value)u.searchParams.set('wire',wire.value);
     u.searchParams.set('route',route.value);
     try{history.replaceState(null,'',u)}catch{}
   }
 }
 wire.onchange=route.onchange=()=>showTable(true);
 panel.hidden=info.hidden=false;showTable(false);
}

if(one('#caseFilters')){
 const box=one('#caseFilters'),query=one('#caseFind'),phase=one('#casePhase'),source=one('#caseSource');
 const buttons=all('[data-kind]',box);
 const isSpecs=box.dataset.scope==='specs',kindKey=isSpecs?'book':'kind',sourceKey=isSpecs?'trade':'source';
 const rows=all('.case-area li').map(el=>({el,tagSet:el.dataset.tags.split(' '),text:normalize(el.textContent+' '+el.dataset.terms)}));
 const params=new URL(location.href).searchParams;
 let kind=buttons.some(b=>b.dataset.kind===params.get(kindKey))?params.get(kindKey):'';
 query.value=(params.get('q')||history.state?.caseTerm||'').slice(0,100);
 for(const [el,key] of [[phase,'phase'],[source,sourceKey]]){
   el.value=params.get(key)||'';
   if(el.selectedIndex<0)el.value='';
 }
 function show(change){
   let count=0;
   const terms=dataSearch(query.value);
   for(const b of buttons)b.setAttribute('aria-pressed',b.dataset.kind===kind);
   for(const r of rows){
     const data=r.el.dataset;
     r.el.hidden=!!((kind&&data.kind!==kind)||(phase.value&&data.phase!==phase.value)||(source.value&&data.source!==source.value)||!hit(terms,r));
     if(!r.el.hidden)count++;
   }
   for(const el of all('.case-area,.case-area .notice-group'))el.hidden=!one('li:not([hidden])',el);
   for(const a of all('.eltoc a')){const box=one(a.hash),n=all('li:not([hidden])',box).length;a.hidden=!n;one('small',a).textContent=n}
   one('#caseCount').textContent=count+' 件';one('#caseNone').hidden=count>0;
   one('#caseShareNote').hidden=!query.value.trim();
   if(change){
     try{history.replaceState({caseTerm:query.value},'',filterUrl(false))}catch{}
   }
 }
 function filterUrl(withQuery){
   const u=new URL(location.href);u.search='';u.hash='';
   for(const [key,v] of [[kindKey,kind],['phase',phase.value],[sourceKey,source.value]])if(v)u.searchParams.set(key,v);
   if(withQuery&&query.value.trim())u.searchParams.set('q',query.value.trim());
   return u.href;
 }
 for(const b of buttons)b.onclick=()=>{kind=b.dataset.kind;show(true)};
 query.oninput=phase.onchange=source.onchange=()=>show(true);
 one('#caseClear').onclick=()=>{kind='';query.value=phase.value=source.value='';show(true)};
 one('#caseShare').onclick=()=>copy(shareFilters(filterUrl(true)));
 box.hidden=false;show(false);
}


if(one('.airdesk')){
 const url=one('.airdesk').dataset.url, rows=all('.airrow'),step=5;
 const ask=one('.airrequest p').textContent;
 const guide=all('.airguide p,.airscope').map(e=>e.textContent).join('\n');
 function packet(items){
   return [one('h1').textContent+'　'+one('.airtitle h2').textContent+'　対象'+items.length+'件',guide,...items.map(el=>[one('.airline',el).textContent.replace('★','　★'),one('h3',el).textContent,one('p',el).textContent,one('.airout',el).textContent].join('\n')),'参照元　'+url].join('\n\n')
 }
 one('#airAsk').onclick=()=>copy(url+'\nこのページの'+one('.airtitle h2').textContent+'を参照。'+ask.replace('下記の項目','掲載項目')+' 番号別に根拠と差分を示し、読めない箇所は未確認に。長いときは5件ずつ、次の番号を残してください。URLを開けない場合は本文の提示を依頼してください。');
 one('#airCopy').onclick=()=>copy(packet(rows));
 let start=0;
 function showBatch(){
   const end=Math.min(start+step,rows.length);
   one('#airPrev').disabled=start===0;
   one('#airNext').disabled=end===rows.length;
   one('#airBatch').textContent=(start+1)+'〜'+end+'件目をコピー';
 }
 one('#airPrev').onclick=()=>{start=Math.max(0,start-step);showBatch()};
 one('#airNext').onclick=()=>{if(start+step<rows.length)start+=step;showBatch()};
 one('#airBatch').onclick=()=>copy(packet(rows.slice(start,start+step)));
 showBatch()
}

if(one('#review')){
 const jobs=all('input[name=work]'),focus=one('#focus'),rows=all('#tasks li');
 const url=new URL(location.href),preset=(url.searchParams.get('work')??'power').split(',');
 jobs.forEach(job=>job.checked=preset.includes(job.value));
 focus.value=url.searchParams.get('focus')||'';
 if(focus.selectedIndex===-1)focus.value='';
 let pending=[];
 function refresh(){
   const selected=jobs.filter(x=>x.checked).map(x=>x.value);
   let count=0;pending=[];
   for(const row of rows){
     row.hidden=!row.dataset.works.split(' ').some(k=>selected.includes(k))||
       (!!focus.value&&!row.dataset.tags.split(' ').includes(focus.value));
     if(row.hidden)continue;
     count++;
     if(!one('input',row).checked)pending.push(row);
   }
   one('#progress').textContent=count?'確認済み '+(count-pending.length)+' / '+count+' 件':selected.length?'この観点の項目はありません。観点を変えてください。':'工事・条件を選んでください。';
   one('#askFive').textContent='未確認の先頭'+Math.min(5,pending.length)+'件をコピー';
   one('#askFive').hidden=pending.length<=5;
   one('#askAll').disabled=!pending.length;
   one('#review .printer').disabled=!count;
   one('#workShare').disabled=!selected.length;
   url.hash='';url.search='';url.searchParams.set('work',selected.join(','));
   if(focus.value)url.searchParams.set('focus',focus.value);
 }
 function questions(n){
   const head=rules+'\n次の項目を提示資料と照合し、該当図番・不整合・追加確認事項を簡潔に示してください。法令、採用仕様、指針、行政指導（東京消防庁の◆印）、実務例は区別し、適用外のときは理由を示してください。';
   copy(head+'\n\n'+pending.slice(0,n).map(row=>'【'+row.dataset.label+'】'+one('strong',row).textContent+'\n'+(row.dataset.works.includes('spec-')?one('small',row).textContent+'\n':'')+one('p',row).textContent+'\n'+shareLink(one('a',row).getAttribute('href'))).join('\n\n'));
 }
 one('#review').addEventListener('change',refresh);
 one('#workClear').onclick=()=>{jobs.forEach(el=>el.checked=false);focus.value='';refresh()};
 one('#workShare').onclick=()=>copy(shareFilters(url));
 one('#askAll').onclick=()=>questions(pending.length);
 one('#askFive').onclick=()=>questions(5);
 refresh();
}

updateMarks();
window.addEventListener('scroll',()=>{one('.toplink').hidden=window.scrollY<670},{passive:true});
one('.toplink').onclick=()=>window.scrollTo(0,0);
})();
