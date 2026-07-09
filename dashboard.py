# -*- coding: utf-8 -*-
"""產生每日網頁儀表板（單一自足 index.html，可發佈到 GitHub Pages）
功能：K-12 升學商機 + AI/方舟/縣市政策 + 同業動態 + 我的收藏(localStorage)"""
import json, datetime, os

def build_dashboard(cases, news, summary, path="site/index.html", competitors=None, days_back=30):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    t = datetime.datetime.now()
    win = f"{(t.date() - datetime.timedelta(days=days_back)):%m/%d}–{t.date():%m/%d}"
    payload = {
        "updated": t.strftime("%Y/%m/%d %H:%M"),
        "window": win,
        "summary": summary,
        "tenders": [{
            "date": str(c["date"]), "type": c["type"], "unit": c["unit"],
            "title": c["title"], "url": c["url"], "keywords": c["keywords"],
            "opp": c["is_opportunity"], "school": c["is_school"],
        } for c in cases],
        "news": [{
            "date": n["date"], "title": n["title"], "source": n["source"],
            "link": n["link"], "policy": n.get("is_policy", False),
            "ai": n.get("is_ai", False), "ark": n.get("is_ark", False),
            "county": n.get("county", ""), "score": n.get("score", 0),
        } for n in news],
        "competitors": [{
            "date": x["date"], "title": x["title"], "source": x["source"],
            "link": x["link"], "company": x["company"],
        } for x in (competitors or [])],
    }
    html = HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False)).replace("__DB__", str(days_back))
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    return path


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>翰林 · K-12 升學商機情報看板</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root{
    --ink:#0F2438; --navy:#1F4E78; --navy-2:#2C6CA6;
    --paper:#EEF2F7; --surface:#FFFFFF; --line:#DCE4EC;
    --text:#1B2733; --body:#455361; --muted:#8091A0;
    --amber:#E08A1E; --amber-bg:#FFF4E2;
    --teal:#0E8A8A; --teal-bg:#E4F4F4;
    --rose:#C0392B; --rose-bg:#FBEBE9;
    --plum:#7A4EA3; --plum-bg:#F1EAF7;
    --gold:#E8A93A;
    --mono:'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
    --sans:'Noto Sans TC',system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--text);font-family:var(--sans);line-height:1.6;-webkit-font-smoothing:antialiased}
  a{color:var(--navy);text-decoration:none} a:hover{text-decoration:underline}
  .wrap{max-width:1120px;margin:0 auto;padding:0 20px}
  header{background:linear-gradient(160deg,var(--ink),var(--navy) 90%);color:#fff}
  .head{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px;padding:26px 0 22px}
  .brand{font-weight:900;font-size:24px;letter-spacing:.5px;line-height:1.2}
  .brand small{display:block;font-weight:500;font-size:13px;opacity:.8;letter-spacing:2px;margin-top:4px}
  .updated{font-family:var(--mono);font-size:12.5px;color:#CFE0F0;text-align:right}
  .updated b{color:#fff}
  .dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#57e389;margin-right:6px;animation:pulse 2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(87,227,137,.6)}70%{box-shadow:0 0 0 7px rgba(87,227,137,0)}100%{box-shadow:0 0 0 0 rgba(87,227,137,0)}}
  .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border-radius:12px;overflow:hidden;margin:-22px 0 22px;box-shadow:0 10px 30px rgba(15,36,56,.12)}
  .stat{background:var(--surface);padding:16px 18px}
  .stat .n{font-family:var(--mono);font-size:34px;font-weight:600;line-height:1;color:var(--ink)}
  .stat .l{font-size:12.5px;color:var(--muted);margin-top:8px;letter-spacing:.5px}
  .stat.ark .n{color:var(--amber)} .stat.ai .n{color:var(--teal)} .stat.opp .n{color:var(--rose)}
  .ark-banner{background:var(--amber-bg);border:1px solid #F0C889;border-left:5px solid var(--amber);border-radius:10px;padding:14px 18px;margin-bottom:18px}
  .ark-banner h2{margin:0 0 6px;font-size:15px;color:#9A5E00;letter-spacing:.5px}
  .ark-banner .it{font-size:13.5px;margin:5px 0}
  .ark-banner .cty{font-family:var(--mono);color:var(--rose);font-size:12px;margin-right:8px}
  .summary{background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--navy);border-radius:10px;padding:16px 20px;margin-bottom:20px;white-space:pre-wrap;font-size:14px;color:var(--body)}
  .summary b.t{display:block;color:var(--navy);font-weight:700;margin-bottom:6px;font-size:13px;letter-spacing:1px}
  .toolbar{position:sticky;top:0;z-index:5;background:var(--paper);padding:12px 0;margin-bottom:6px;border-bottom:1px solid var(--line)}
  .search{width:100%;padding:11px 14px;border:1px solid var(--line);border-radius:9px;font-size:14px;font-family:var(--sans);background:var(--surface)}
  .search:focus{outline:2px solid var(--navy-2);border-color:transparent}
  .rowfilters{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px;align-items:center}
  .tab,.chip{border:1px solid var(--line);background:var(--surface);color:var(--body);padding:6px 12px;border-radius:999px;font-size:12.5px;cursor:pointer;font-family:var(--sans);user-select:none}
  .tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .chip.on{background:var(--navy);color:#fff;border-color:var(--navy)}
  .tab .b{font-family:var(--mono);font-size:11px;opacity:.7;margin-left:3px}
  .sep{flex:1} .muted{color:var(--muted);font-size:12px;font-family:var(--mono)}
  h3.sec{font-size:15px;letter-spacing:1px;color:var(--ink);margin:24px 0 12px;display:flex;align-items:center;gap:8px}
  h3.sec .c{font-family:var(--mono);font-size:12px;color:#fff;background:var(--navy);padding:2px 9px;border-radius:999px;font-weight:500}
  .hint{font-size:12.5px;color:var(--muted);margin:0 0 10px}
  .grid2{display:grid;grid-template-columns:1.6fr 1fr;gap:20px;align-items:start}
  .card{background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
  .item{position:relative;padding:13px 46px 13px 16px;border-bottom:1px solid var(--line);border-left:4px solid transparent}
  .item:last-child{border-bottom:none}
  .item:hover{background:#F7FAFD}
  .item .body{display:block}
  .item.rail-ark{border-left-color:var(--amber)}
  .item.rail-ai{border-left-color:var(--teal)}
  .item.rail-opp{border-left-color:var(--rose)}
  .item.rail-pol{border-left-color:var(--navy-2)}
  .item.rail-comp{border-left-color:var(--plum)}
  .star{position:absolute;right:10px;top:10px;border:none;background:none;cursor:pointer;font-size:19px;color:#C7D0D9;line-height:1;padding:2px}
  .star:hover{color:var(--gold)} .star.on{color:var(--gold)}
  .meta{font-family:var(--mono);font-size:11.5px;color:var(--muted);display:flex;gap:10px;flex-wrap:wrap;margin-bottom:3px}
  .ttl{font-size:14px;color:var(--text);font-weight:500}
  .unit{font-size:12.5px;color:var(--body);margin-top:2px}
  .badge{font-size:11px;font-family:var(--mono);padding:1px 7px;border-radius:5px;font-weight:600}
  .b-ark{background:var(--amber-bg);color:#9A5E00} .b-ai{background:var(--teal-bg);color:var(--teal)}
  .b-opp{background:var(--rose-bg);color:var(--rose)} .b-cty{background:#EAF0F6;color:var(--navy)}
  .b-comp{background:var(--plum-bg);color:var(--plum)}
  .kw{font-size:11px;color:var(--muted);margin-top:2px}
  .empty{padding:22px;text-align:center;color:var(--muted);font-size:13px}
  footer{color:var(--muted);font-size:12px;text-align:center;padding:30px 0 40px;line-height:1.8}
  @media(max-width:820px){.stats{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}.head{padding:20px 0}.updated{text-align:left}}
</style>
</head>
<body>
<header>
  <div class="wrap head">
    <div class="brand">K-12 升學商機情報看板<small>翰林 · 政府標案 × 教育政策 × 同業動態</small></div>
    <div class="updated"><span class="dot"></span>最後更新 <b id="upd"></b><br>資料範圍 <span id="wk"></span>（近 __DB__ 日）</div>
  </div>
</header>
<div class="wrap">
  <div class="stats" id="stats"></div>
  <div id="ark"></div>
  <div class="summary"><b class="t">近期情報摘要</b><span id="sum"></span></div>
  <div class="toolbar">
    <input class="search" id="q" placeholder="搜尋標案／新聞／機關／縣市／同業…">
    <div class="rowfilters" id="tabs">
      <span class="tab on" data-t="all">全部</span>
      <span class="tab" data-t="opp">🎯 商機</span>
      <span class="tab" data-t="ark">⚓ 方舟</span>
      <span class="tab" data-t="ai">🤖 AI 政策</span>
      <span class="tab" data-t="policy">📋 政策</span>
      <span class="tab" data-t="comp">🏢 同業</span>
      <span class="tab" data-t="news">📰 新聞</span>
      <span class="tab" data-t="saved">⭐ 收藏<span class="b" id="savedN">0</span></span>
      <span class="sep"></span><span class="muted" id="count"></span>
    </div>
    <div class="rowfilters" id="counties"></div>
  </div>
  <div id="view"></div>
  <footer>
    標案來源：政府電子採購網（openfun/g0v API）　·　新聞／同業來源：Google News<br>
    每日自動更新 · K-12 升學導向 · 收藏儲存在你的瀏覽器，不受一個月範圍限制
  </footer>
</div>
<script>
const DATA = __PAYLOAD__;
document.getElementById('upd').textContent = DATA.updated;
document.getElementById('wk').textContent = DATA.window;
document.getElementById('sum').textContent = DATA.summary;
function esc(s){return (s||'').replace(/[&<>]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));}
function hot(s){return s>=4?'🔥':(s>=2?'⭐':'');}
function fmtd(d){return (d&&d.length===8)?`${d.slice(4,6)}/${d.slice(6)}`:d;}

// ---- 正規化成統一物件（方便渲染與收藏）----
function nrmTender(t){return {id:'t:'+t.url,kind:'tender',date:fmtd(t.date),sub:t.type,title:t.title,
  unit:t.unit,link:t.url,keywords:t.keywords,opp:t.opp,school:t.school};}
function nrmNews(n){return {id:'n:'+n.link,kind:'news',date:n.date,sub:n.source,title:n.title,link:n.link,
  county:n.county,ai:n.ai,ark:n.ark,policy:n.policy,score:n.score};}
function nrmComp(c){return {id:'c:'+c.link,kind:'competitor',date:c.date,sub:c.source,title:c.title,
  link:c.link,company:c.company};}

const tenders=DATA.tenders.map(nrmTender);
const allnews=DATA.news.map(nrmNews);
const comps=DATA.competitors.map(nrmComp);
const opps=tenders.filter(t=>t.opp);
const policy=allnews.filter(n=>n.policy);
const ai=policy.filter(n=>n.ai);
const ark=policy.filter(n=>n.ark);
const other=allnews.filter(n=>!n.policy);
const counties=[...new Set(policy.map(n=>n.county).filter(Boolean))].sort((a,b)=>policy.filter(n=>n.county===b).length-policy.filter(n=>n.county===a).length);
const companies=[...new Set(comps.map(c=>c.company))];

// ---- 收藏：存瀏覽器 localStorage（不受一個月限制）----
const SKEY='sib_saved_v1';
function getSaved(){try{return JSON.parse(localStorage.getItem(SKEY)||'[]');}catch(e){return[];}}
function setSaved(a){try{localStorage.setItem(SKEY,JSON.stringify(a));}catch(e){}}
function isSaved(id){return getSaved().some(x=>x.id===id);}
function toggleSave(o){let a=getSaved();const i=a.findIndex(x=>x.id===o.id);
  if(i>=0)a.splice(i,1);else a.unshift(Object.assign({savedAt:new Date().toISOString().slice(0,10)},o));
  setSaved(a);document.getElementById('savedN').textContent=a.length;render();}

// ---- 統計 ----
document.getElementById('stats').innerHTML=[
  ['opp',opps.length,'商機（可切入招標）'],
  ['ai',ai.length,'AI 教育政策焦點'],
  ['',counties.length,'有政策動向的縣市'],
  ['ark',ark.length,'⚓ AI人才方舟動向'],
].map(([c,n,l])=>`<div class="stat ${c}"><div class="n">${n}</div><div class="l">${l}</div></div>`).join('');
if(ark.length){document.getElementById('ark').innerHTML=
  `<div class="ark-banner"><h2>⚓ 教育部 AI 人才方舟計畫（旗艦政策 · 最高優先）</h2>`+
  ark.map(n=>`<div class="it"><span class="cty">${n.county||'中央'}</span><a href="${n.link}" target="_blank">${esc(n.title)}</a></div>`).join('')+`</div>`;}
document.getElementById('counties').innerHTML=`<span class="chip cty-chip on" data-c="">全部縣市</span>`+
  counties.map(c=>`<span class="chip cty-chip" data-c="${c}">${c} <span class="kw">${policy.filter(n=>n.county===c).length}</span></span>`).join('');
document.getElementById('savedN').textContent=getSaved().length;

let state={tab:'all',county:'',company:'',q:''};

// ---- 卡片 ----
function card(o){
  const saved=isSaved(o.id);
  const rail=o.ark?'rail-ark':(o.ai?'rail-ai':(o.opp?'rail-opp':(o.kind==='competitor'?'rail-comp':(o.policy?'rail-pol':''))));
  let badges='';
  if(o.kind==='tender'){badges=(o.opp?'<span class="badge b-opp">商機</span> ':'')+(o.school?'<span class="badge b-cty">🏫學校</span> ':'');}
  if(o.kind==='news'){badges=(o.ark?'<span class="badge b-ark">⚓方舟</span> ':'')+(o.ai&&!o.ark?'<span class="badge b-ai">🤖AI</span> ':'')+(o.county?`<span class="badge b-cty">${o.county}</span> `:'');}
  if(o.kind==='competitor'){badges=`<span class="badge b-comp">${esc(o.company)}</span> `;}
  const metaExtra=(o.kind==='news')?` <span>${hot(o.score)}</span>`:'';
  return `<div class="item ${rail}">
    <button class="star ${saved?'on':''}" data-id="${o.id}" aria-label="收藏">${saved?'★':'☆'}</button>
    <a class="body" href="${o.link}" target="_blank">
      <div class="meta"><span>${o.date||''}</span><span>${esc(o.sub||'')}</span>${metaExtra}</div>
      <div class="ttl">${badges}${esc(o.title)}</div>
      ${o.unit?`<div class="unit">${esc(o.unit)}</div>`:''}
      ${o.keywords&&o.keywords.length?`<div class="kw">命中：${o.keywords.join('、')}</div>`:''}
    </a></div>`;
}
function box(arr,empty){return arr.length?`<div class="card">${arr.map(card).join('')}</div>`:`<div class="card"><div class="empty">${empty}</div></div>`;}
function m(o){return !state.q||((o.title+(o.sub||'')+(o.unit||'')+(o.county||'')+(o.company||'')+((o.keywords||[]).join(''))).toLowerCase().includes(state.q.toLowerCase()));}

function render(){
  const v=document.getElementById('view');const T=state.tab;
  const fo=opps.filter(m), fp=policy.filter(n=>(!state.county||n.county===state.county)&&m(n));
  const fnn=other.filter(m), fai=ai.filter(m), fark=ark.filter(m);
  const fc=comps.filter(c=>(!state.company||c.company===state.company)&&m(c));
  let h='';
  if(T==='all'||T==='opp'){h+=`<h3 class="sec">🎯 商機（進行中招標）<span class="c">${fo.length}</span></h3>`+box(fo,'目前沒有符合條件的商機。');}
  if(T==='all'){
    h+=`<div class="grid2"><div><h3 class="sec">🤖 AI 教育政策焦點<span class="c">${fai.length}</span></h3>`+box(fai,'近一個月無 AI 教育政策動向。')+
       `</div><div><h3 class="sec">📋 政策動向（依縣市）<span class="c">${fp.length}</span></h3>`+box(fp.slice(0,40),'無符合的政策新聞。')+`</div></div>`;
    h+=`<h3 class="sec">🏢 同業動態<span class="c">${fc.length}</span></h3>`+compChips()+box(fc.slice(0,30),'近一個月無同業新聞。');
  }
  else if(T==='opp'){}
  else if(T==='ark'){h+=`<h3 class="sec">⚓ AI 人才方舟計畫<span class="c">${fark.length}</span></h3>`+box(fark,'近一個月無方舟計畫新聞（偵測已就位，一出現即置頂）。');}
  else if(T==='ai'){h+=`<h3 class="sec">🤖 AI 教育政策焦點<span class="c">${fai.length}</span></h3>`+box(fai,'近一個月無 AI 教育政策動向。');}
  else if(T==='policy'){h+=`<h3 class="sec">📋 教育政策動向<span class="c">${fp.length}</span></h3>`+box(fp,'無符合的政策新聞。');}
  else if(T==='comp'){h+=`<h3 class="sec">🏢 同業動態（競品比較）<span class="c">${fc.length}</span></h3><p class="hint">點公司名可單看該同業。資料為近一個月報導。</p>`+compChips()+box(fc,'近一個月無同業新聞。');}
  else if(T==='news'){h+=`<h3 class="sec">📰 其他教育新聞<span class="c">${fnn.length}</span></h3>`+box(fnn,'無其他新聞。');}
  else if(T==='saved'){const sv=getSaved().filter(m);
    h+=`<h3 class="sec">⭐ 我的收藏<span class="c">${sv.length}</span></h3><p class="hint">收藏儲存在此瀏覽器，不受一個月資料範圍限制。再按一次 ★ 可移除。</p>`+box(sv,'還沒有收藏。點任一則右上角的 ☆ 就會存起來。');}
  v.innerHTML=h;
  document.getElementById('count').textContent=`商機 ${fo.length}｜政策 ${fp.length}｜同業 ${fc.length}`;
}
function compChips(){return `<div class="rowfilters"><span class="chip comp-chip ${state.company===''?'on':''}" data-co="">全部同業</span>`+
  companies.map(c=>`<span class="chip comp-chip ${state.company===c?'on':''}" data-co="${c}">${c} <span class="kw">${comps.filter(x=>x.company===c).length}</span></span>`).join('')+`</div>`;}

document.getElementById('tabs').addEventListener('click',e=>{const t=e.target.closest('.tab');if(!t)return;
  document.querySelectorAll('#tabs .tab').forEach(x=>x.classList.remove('on'));t.classList.add('on');state.tab=t.dataset.t;render();});
document.getElementById('counties').addEventListener('click',e=>{const c=e.target.closest('.cty-chip');if(!c)return;
  document.querySelectorAll('.cty-chip').forEach(x=>x.classList.remove('on'));c.classList.add('on');state.county=c.dataset.c;
  if(state.tab==='all'||state.tab==='opp'){state.tab='policy';document.querySelectorAll('#tabs .tab').forEach(x=>x.classList.toggle('on',x.dataset.t==='policy'));}render();});
document.getElementById('q').addEventListener('input',e=>{state.q=e.target.value;render();});
document.getElementById('view').addEventListener('click',e=>{
  const s=e.target.closest('.star');
  if(s){e.preventDefault();const id=s.dataset.id;
    const all=[...tenders,...allnews,...comps,...getSaved()];const o=all.find(x=>x.id===id);if(o)toggleSave(o);return;}
  const co=e.target.closest('.comp-chip');
  if(co){state.company=co.dataset.co;render();}
});
render();
</script>
</body>
</html>"""
