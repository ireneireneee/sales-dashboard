# -*- coding: utf-8 -*-
"""產生每日網頁儀表板（單一自足 index.html，可發佈到 GitHub Pages）"""
import json, datetime

def build_dashboard(cases, news, summary, path="site/index.html"):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    t = datetime.datetime.now()
    week = f"{(t.date() - datetime.timedelta(days=7)):%m/%d}–{t.date():%m/%d}"
    payload = {
        "updated": t.strftime("%Y/%m/%d %H:%M"),
        "week": week,
        "summary": summary,
        "tenders": [{
            "date": str(c["date"]),
            "type": c["type"],
            "unit": c["unit"],
            "title": c["title"],
            "url": c["url"],
            "keywords": c["keywords"],
            "opp": c["is_opportunity"],
            "school": c["is_school"],
        } for c in cases],
        "news": [{
            "date": n["date"],
            "title": n["title"],
            "source": n["source"],
            "link": n["link"],
            "policy": n.get("is_policy", False),
            "ai": n.get("is_ai", False),
            "ark": n.get("is_ark", False),
            "county": n.get("county", ""),
            "score": n.get("score", 0),
        } for n in news],
    }
    html = HTML_TEMPLATE.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False))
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
    --amber:#E08A1E; --amber-bg:#FFF4E2;      /* 方舟 */
    --teal:#0E8A8A; --teal-bg:#E4F4F4;         /* AI */
    --rose:#C0392B; --rose-bg:#FBEBE9;         /* 商機/急件 */
    --mono:'IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
    --sans:'Noto Sans TC',system-ui,-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--text);font-family:var(--sans);line-height:1.6;
       -webkit-font-smoothing:antialiased}
  a{color:var(--navy);text-decoration:none}
  a:hover{text-decoration:underline}
  .wrap{max-width:1120px;margin:0 auto;padding:0 20px}

  /* Header */
  header{background:linear-gradient(160deg,var(--ink),var(--navy) 90%);color:#fff}
  .head{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;
        gap:12px;padding:26px 0 22px}
  .brand{font-weight:900;font-size:24px;letter-spacing:.5px;line-height:1.2}
  .brand small{display:block;font-weight:500;font-size:13px;opacity:.8;letter-spacing:2px;margin-top:4px}
  .updated{font-family:var(--mono);font-size:12.5px;color:#CFE0F0;text-align:right}
  .updated b{color:#fff}
  .dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#57e389;margin-right:6px;
       box-shadow:0 0 0 0 rgba(87,227,137,.7);animation:pulse 2s infinite}
  @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(87,227,137,.6)}70%{box-shadow:0 0 0 7px rgba(87,227,137,0)}
                   100%{box-shadow:0 0 0 0 rgba(87,227,137,0)}}

  /* Stat strip */
  .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);
         border-radius:12px;overflow:hidden;margin:-22px 0 22px;box-shadow:0 10px 30px rgba(15,36,56,.12)}
  .stat{background:var(--surface);padding:16px 18px}
  .stat .n{font-family:var(--mono);font-size:34px;font-weight:600;line-height:1;color:var(--ink)}
  .stat .l{font-size:12.5px;color:var(--muted);margin-top:8px;letter-spacing:.5px}
  .stat.ark .n{color:var(--amber)} .stat.ai .n{color:var(--teal)} .stat.opp .n{color:var(--rose)}

  /* Ark banner */
  .ark-banner{background:var(--amber-bg);border:1px solid #F0C889;border-left:5px solid var(--amber);
              border-radius:10px;padding:14px 18px;margin-bottom:18px}
  .ark-banner h2{margin:0 0 6px;font-size:15px;color:#9A5E00;letter-spacing:.5px}
  .ark-banner .it{font-size:13.5px;margin:5px 0}
  .ark-banner .cty{font-family:var(--mono);color:var(--rose);font-size:12px;margin-right:8px}

  /* Summary */
  .summary{background:var(--surface);border:1px solid var(--line);border-left:5px solid var(--navy);
           border-radius:10px;padding:16px 20px;margin-bottom:20px;white-space:pre-wrap;font-size:14px;color:var(--body)}
  .summary b.t{display:block;color:var(--navy);font-weight:700;margin-bottom:6px;font-size:13px;letter-spacing:1px}

  /* Toolbar */
  .toolbar{position:sticky;top:0;z-index:5;background:var(--paper);padding:12px 0;margin-bottom:6px;
           border-bottom:1px solid var(--line)}
  .search{width:100%;padding:11px 14px;border:1px solid var(--line);border-radius:9px;font-size:14px;
          font-family:var(--sans);background:var(--surface)}
  .search:focus{outline:2px solid var(--navy-2);border-color:transparent}
  .rowfilters{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px;align-items:center}
  .tab,.chip{border:1px solid var(--line);background:var(--surface);color:var(--body);
             padding:6px 12px;border-radius:999px;font-size:12.5px;cursor:pointer;font-family:var(--sans)}
  .tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
  .chip.on{background:var(--navy);color:#fff;border-color:var(--navy)}
  .sep{flex:1}
  .muted{color:var(--muted);font-size:12px;font-family:var(--mono)}

  /* Sections & cards */
  h3.sec{font-size:15px;letter-spacing:1px;color:var(--ink);margin:26px 0 12px;
         display:flex;align-items:center;gap:8px}
  h3.sec .c{font-family:var(--mono);font-size:12px;color:#fff;background:var(--navy);
            padding:2px 9px;border-radius:999px;font-weight:500}
  .grid2{display:grid;grid-template-columns:1.6fr 1fr;gap:20px;align-items:start}
  .card{background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
  .item{display:block;padding:13px 16px;border-bottom:1px solid var(--line);border-left:4px solid transparent}
  .item:last-child{border-bottom:none}
  .item:hover{background:#F7FAFD;text-decoration:none}
  .item.rail-ark{border-left-color:var(--amber)}
  .item.rail-ai{border-left-color:var(--teal)}
  .item.rail-opp{border-left-color:var(--rose)}
  .item.rail-pol{border-left-color:var(--navy-2)}
  .meta{font-family:var(--mono);font-size:11.5px;color:var(--muted);display:flex;gap:10px;flex-wrap:wrap;margin-bottom:3px}
  .ttl{font-size:14px;color:var(--text);font-weight:500}
  .unit{font-size:12.5px;color:var(--body);margin-top:2px}
  .badge{font-size:11px;font-family:var(--mono);padding:1px 7px;border-radius:5px;font-weight:600}
  .b-ark{background:var(--amber-bg);color:#9A5E00} .b-ai{background:var(--teal-bg);color:var(--teal)}
  .b-opp{background:var(--rose-bg);color:var(--rose)} .b-cty{background:#EAF0F6;color:var(--navy)}
  .kw{font-size:11px;color:var(--muted)}
  .empty{padding:22px;text-align:center;color:var(--muted);font-size:13px}
  footer{color:var(--muted);font-size:12px;text-align:center;padding:30px 0 40px;line-height:1.8}
  @media(max-width:820px){.stats{grid-template-columns:repeat(2,1fr)}.grid2{grid-template-columns:1fr}
    .head{padding:20px 0}.updated{text-align:left}}
</style>
</head>
<body>
<header>
  <div class="wrap head">
    <div class="brand">K-12 升學商機情報看板<small>翰林 · 政府標案 × 教育政策每日監測</small></div>
    <div class="updated"><span class="dot"></span>最後更新 <b id="upd"></b><br>資料範圍 <span id="wk"></span>（近 7 日）</div>
  </div>
</header>

<div class="wrap">
  <div class="stats" id="stats"></div>
  <div id="ark"></div>
  <div class="summary"><b class="t">今日情報摘要</b><span id="sum"></span></div>

  <div class="toolbar">
    <input class="search" id="q" placeholder="搜尋標案／新聞／機關／縣市關鍵字…">
    <div class="rowfilters" id="tabs">
      <span class="tab on" data-t="all">全部</span>
      <span class="tab" data-t="opp">🎯 商機</span>
      <span class="tab" data-t="ark">⚓ 方舟計畫</span>
      <span class="tab" data-t="ai">🤖 AI 政策</span>
      <span class="tab" data-t="policy">📋 政策動向</span>
      <span class="tab" data-t="news">📰 其他新聞</span>
      <span class="sep"></span>
      <span class="muted" id="count"></span>
    </div>
    <div class="rowfilters" id="counties"></div>
  </div>

  <div id="view"></div>

  <footer>
    標案來源：政府電子採購網（openfun/g0v API）　·　新聞來源：Google News<br>
    由「學校招標與市場情報自動監測官」每日自動更新 · K-12 升學導向
  </footer>
</div>

<script>
const DATA = __PAYLOAD__;
document.getElementById('upd').textContent = DATA.updated;
document.getElementById('wk').textContent = DATA.week;
document.getElementById('sum').textContent = DATA.summary;

const opps  = DATA.tenders.filter(t=>t.opp);
const policy= DATA.news.filter(n=>n.policy);
const ai    = policy.filter(n=>n.ai);
const ark   = policy.filter(n=>n.ark);
const other = DATA.news.filter(n=>!n.policy);
const counties = [...new Set(policy.map(n=>n.county).filter(Boolean))]
                 .sort((a,b)=>policy.filter(n=>n.county===b).length-policy.filter(n=>n.county===a).length);

// Stats
document.getElementById('stats').innerHTML = [
  ['opp', opps.length, '本週商機（可切入招標）'],
  ['ai', ai.length, 'AI 教育政策焦點'],
  ['', counties.length, '有政策動向的縣市'],
  ['ark', ark.length, '⚓ AI人才方舟動向'],
].map(([c,n,l])=>`<div class="stat ${c}"><div class="n">${n}</div><div class="l">${l}</div></div>`).join('');

// Ark banner
if(ark.length){
  document.getElementById('ark').innerHTML =
   `<div class="ark-banner"><h2>⚓ 教育部 AI 人才方舟計畫（旗艦政策 · 最高優先）</h2>`+
   ark.map(n=>`<div class="it"><span class="cty">${n.county||'中央'}</span>`+
     `<a href="${n.link}" target="_blank">${esc(n.title)}</a> `+
     `<span class="kw">（${esc(n.source)}）</span></div>`).join('')+`</div>`;
}

// County chips
document.getElementById('counties').innerHTML =
  `<span class="chip cty-chip on" data-c="">全部縣市</span>` +
  counties.map(c=>`<span class="chip cty-chip" data-c="${c}">${c} <span class="kw">${policy.filter(n=>n.county===c).length}</span></span>`).join('');

let state={tab:'all', county:'', q:''};

function esc(s){return (s||'').replace(/[&<>]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));}
function hot(s){return s>=4?'🔥':(s>=2?'⭐':'');}

function tenderCard(t){
  const rail = t.opp?'rail-opp':'';
  const badges = (t.opp?'<span class="badge b-opp">商機</span> ':'') + (t.school?'<span class="badge b-cty">🏫學校</span> ':'');
  return `<a class="item ${rail}" href="${t.url}" target="_blank">
    <div class="meta"><span>${fmtd(t.date)}</span><span>${esc(t.type)}</span></div>
    <div class="ttl">${badges}${esc(t.title)}</div>
    <div class="unit">${esc(t.unit)}</div>
    <div class="kw">命中：${t.keywords.join('、')}</div></a>`;
}
function newsCard(n){
  const rail = n.ark?'rail-ark':(n.ai?'rail-ai':(n.policy?'rail-pol':''));
  const badges = (n.ark?'<span class="badge b-ark">⚓方舟</span> ':'')+(n.ai&&!n.ark?'<span class="badge b-ai">🤖AI</span> ':'')+(n.county?`<span class="badge b-cty">${n.county}</span> `:'');
  return `<a class="item ${rail}" href="${n.link}" target="_blank">
    <div class="meta"><span>${n.date}</span><span>${esc(n.source)}</span><span>${hot(n.score)}</span></div>
    <div class="ttl">${badges}${esc(n.title)}</div></a>`;
}
function fmtd(d){return d.length===8?`${d.slice(4,6)}/${d.slice(6)}`:d;}
function box(items, fn, empty){
  if(!items.length) return `<div class="card"><div class="empty">${empty}</div></div>`;
  return `<div class="card">${items.map(fn).join('')}</div>`;
}
function match(text){return !state.q || text.toLowerCase().includes(state.q.toLowerCase());}

function render(){
  const view=document.getElementById('view');
  const fp = policy.filter(n=>(!state.county||n.county===state.county) && match(n.title+n.source+n.county));
  const fo = opps.filter(t=>match(t.title+t.unit+t.keywords.join()));
  const fn = other.filter(n=>match(n.title+n.source));
  let html='';
  const T=state.tab;
  if(T==='all'||T==='opp'){
    html+=`<h3 class="sec">🎯 本週商機（進行中招標）<span class="c">${fo.length}</span></h3>`+box(fo,tenderCard,'目前沒有符合條件的商機。調整搜尋或稍後再看。');
  }
  if(T==='all'){
    html+=`<div class="grid2"><div><h3 class="sec">🤖 AI 教育政策焦點<span class="c">${ai.filter(n=>match(n.title)).length}</span></h3>`+
          box(ai.filter(n=>match(n.title)),newsCard,'本週無 AI 教育政策動向。')+`</div>`+
          `<div><h3 class="sec">📋 政策動向（依縣市）<span class="c">${fp.length}</span></h3>`+
          box(fp.slice(0,40),newsCard,'無符合的政策新聞。')+`</div></div>`;
  } else if(T==='ai'){
    html+=`<h3 class="sec">🤖 AI 教育政策焦點<span class="c">${ai.filter(n=>match(n.title)).length}</span></h3>`+box(ai.filter(n=>match(n.title)),newsCard,'本週無 AI 教育政策動向。');
  } else if(T==='ark'){
    html+=`<h3 class="sec">⚓ AI 人才方舟計畫<span class="c">${ark.filter(n=>match(n.title)).length}</span></h3>`+box(ark.filter(n=>match(n.title)),newsCard,'本週無方舟計畫相關新聞（偵測已就位，一出現即置頂）。');
  } else if(T==='policy'){
    html+=`<h3 class="sec">📋 教育政策動向<span class="c">${fp.length}</span></h3>`+box(fp,newsCard,'無符合的政策新聞。');
  } else if(T==='news'){
    html+=`<h3 class="sec">📰 其他教育新聞<span class="c">${fn.length}</span></h3>`+box(fn,newsCard,'無其他新聞。');
  }
  view.innerHTML=html;
  document.getElementById('count').textContent = `商機 ${fo.length}｜政策 ${fp.length}`;
}

document.getElementById('tabs').addEventListener('click',e=>{
  if(!e.target.dataset.t) return;
  document.querySelectorAll('#tabs .tab').forEach(x=>x.classList.remove('on'));
  e.target.classList.add('on'); state.tab=e.target.dataset.t; render();
});
document.getElementById('counties').addEventListener('click',e=>{
  if(e.target.dataset.c===undefined) return;
  const chip=e.target.closest('.cty-chip'); if(!chip) return;
  document.querySelectorAll('.cty-chip').forEach(x=>x.classList.remove('on'));
  chip.classList.add('on'); state.county=chip.dataset.c;
  if(state.tab==='all'||state.tab==='opp'){state.tab='policy';
    document.querySelectorAll('#tabs .tab').forEach(x=>x.classList.toggle('on',x.dataset.t==='policy'));}
  render();
});
document.getElementById('q').addEventListener('input',e=>{state.q=e.target.value;render();});
render();
</script>
</body>
</html>"""
