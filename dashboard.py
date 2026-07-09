# -*- coding: utf-8 -*-
"""產生每日網頁儀表板（單一自足 index.html，可發佈到 GitHub Pages）
功能：K-12 升學商機 + AI/方舟/縣市政策 + 同業動態 + 我的收藏(localStorage)"""
import json, datetime, os

LOGO_B64 = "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"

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
    html = (HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))
            .replace("__DB__", str(days_back))
            .replace("__LOGO__", "data:image/png;base64," + LOGO_B64))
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
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&display=swap" rel="stylesheet">
<style>
  :root{
    /* 翰林品牌 token */
    --ink:#191919;      /* Hanlin Black：標題/內文 */
    --navy:#0B5EAC;     /* Hanlin Blue：主色（連結、作用中） */
    --navy-2:#72A0CB;   /* Hanlin Blue Light：hover */
    --paper:#F6F7F9;    /* Big Gray：頁面底色 */
    --surface:#FFFFFF; --line:#E6E8EB;
    --text:#191919; --body:#333333; --muted:#6B6B6B;  /* Font Gray */
    --amber:#0B5EAC; --amber-bg:#E7F0F9;   /* ⚓方舟＝主色藍（旗艦） */
    --teal:#50ABD3;  --teal-bg:#E9F5FA;    /* 🤖AI＝Sky Blue */
    --rose:#DF4C4C;  --rose-bg:#FCEBEB;    /* 🎯商機＝警示紅（立即行動） */
    --plum:#6B6B6B;  --plum-bg:#F0F1F2;    /* 🏢同業＝中性灰 */
    --gold:#F0A500;  /* 收藏星標 */
    --mono:'Noto Sans TC',system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;
    --sans:'Noto Sans TC',system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--text);font-family:var(--sans);line-height:1.8;-webkit-font-smoothing:antialiased}
  a{color:var(--navy);text-decoration:none} a:hover{text-decoration:underline}
  .wrap{max-width:1120px;margin:0 auto;padding:0 20px}
  header{background:var(--surface);border-bottom:3px solid var(--navy);box-shadow:0 1px 0 var(--line)}
  .head{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;padding:16px 0}
  .lockup{display:flex;align-items:center;gap:14px;min-width:0}
  .logo{height:40px;width:auto;display:block}
  .titles{border-left:1px solid var(--line);padding-left:14px}
  .brand{font-weight:700;font-size:22px;letter-spacing:0;line-height:1.25;color:var(--ink)}
  .tagline{font-size:12.5px;color:var(--muted);letter-spacing:1px;margin-top:2px}
  .updated{font-family:var(--sans);font-variant-numeric:tabular-nums;font-size:12.5px;color:var(--muted);text-align:right;line-height:1.6}
  .updated b{color:var(--ink)}
  .dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#33B36B;margin-right:6px;animation:pulse 2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(87,227,137,.6)}70%{box-shadow:0 0 0 7px rgba(87,227,137,0)}100%{box-shadow:0 0 0 0 rgba(87,227,137,0)}}
  .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border-radius:12px;overflow:hidden;margin:22px 0;box-shadow:0 6px 20px rgba(25,25,25,.08)}
  .stat{background:var(--surface);padding:16px 18px}
  .stat .n{font-family:var(--sans);font-variant-numeric:tabular-nums;font-size:32px;font-weight:700;line-height:1;color:var(--ink)}
  .stat .l{font-size:12.5px;color:var(--muted);margin-top:8px;letter-spacing:.5px}
  .stat.ark .n{color:var(--amber)} .stat.ai .n{color:var(--teal)} .stat.opp .n{color:var(--rose)}
  .ark-banner{background:var(--amber-bg);border:1px solid #BcD6EC;border-left:5px solid var(--amber);border-radius:10px;padding:16px 18px;margin-bottom:18px}
  .ark-banner h2{margin:0 0 8px;font-size:18px;font-weight:700;color:var(--amber);letter-spacing:0}
  .ark-banner .it{font-size:13.5px;margin:5px 0}
  .ark-banner .cty{font-family:var(--mono);color:var(--rose);font-size:12px;margin-right:8px}
  .summary{background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--navy);border-radius:10px;padding:16px 20px;margin-bottom:20px;white-space:pre-wrap;font-size:14px;color:var(--body)}
  .summary b.t{display:block;color:var(--navy);font-weight:700;margin-bottom:8px;font-size:16px;letter-spacing:0}
  .toolbar{position:sticky;top:0;z-index:5;background:var(--paper);padding:12px 0;margin-bottom:6px;border-bottom:1px solid var(--line)}
  .search{width:100%;padding:11px 14px;border:1px solid var(--line);border-radius:9px;font-size:14px;font-family:var(--sans);background:var(--surface)}
  .search:focus{outline:2px solid var(--navy-2);border-color:transparent}
  .rowfilters{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px;align-items:center}
  .tab,.chip{border:1px solid var(--line);background:var(--surface);color:var(--body);padding:6px 12px;border-radius:999px;font-size:12.5px;cursor:pointer;font-family:var(--sans);user-select:none}
  .tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .chip.on{background:var(--navy);color:#fff;border-color:var(--navy)}
  .tab .b{font-family:var(--sans);font-variant-numeric:tabular-nums;font-size:11px;opacity:.7;margin-left:3px}
  .sep{flex:1} .muted{color:var(--muted);font-size:12px;font-family:var(--mono)}
  h3.sec{font-size:18px;font-weight:500;letter-spacing:0;color:var(--ink);margin:26px 0 12px;display:flex;align-items:center;gap:8px}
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
  .meta{font-family:var(--sans);font-variant-numeric:tabular-nums;font-size:12px;color:var(--muted);display:flex;gap:10px;flex-wrap:wrap;margin-bottom:4px;line-height:1.5}
  .ttl{font-size:16px;color:var(--text);font-weight:500;line-height:1.6}
  .unit{font-size:13px;color:var(--body);margin-top:3px;line-height:1.6}
  .badge{font-size:12px;font-family:var(--sans);padding:1px 8px;border-radius:5px;font-weight:500}
  .b-ark{background:var(--amber-bg);color:var(--amber)} .b-ai{background:var(--teal-bg);color:var(--teal)}
  .b-opp{background:var(--rose-bg);color:var(--rose)} .b-cty{background:#EAF0F6;color:var(--navy)}
  .b-comp{background:var(--plum-bg);color:var(--plum)}
  .kw{font-size:11px;color:var(--muted);margin-top:2px}
  .empty{padding:22px;text-align:center;color:var(--muted);font-size:13px}
  footer{color:var(--muted);font-size:12px;text-align:center;padding:30px 0 40px;line-height:1.8}
  @media(max-width:820px){.stats{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}.updated{text-align:left;width:100%}.logo{height:34px}.brand{font-size:19px}}
</style>
</head>
<body>
<header>
  <div class="wrap head">
    <div class="lockup">
      <img class="logo" src="__LOGO__" alt="翰林教育科技">
      <div class="titles">
        <div class="brand">K-12 升學商機情報看板</div>
        <div class="tagline">政府標案 × 教育政策 × 同業動態</div>
      </div>
    </div>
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
