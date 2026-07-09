# -*- coding: utf-8 -*-
"""同業動態監測 — 依公司分別擷取 Google News，供競品比較"""
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
import datetime, time, re
from email.utils import parsedate_to_datetime
from news_monitor import is_stale

GN = "https://news.google.com/rss/search?q={q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
HDR = {"User-Agent": "Mozilla/5.0 (SchoolIntelBot competitor reader)"}

# 同業設定：顯示名 -> {查詢字串, 排除詞(避免同名雜訊)}
# 想增減同業，改這個字典即可。
COMPETITORS = {
    "力宇教育": {"q": "力宇教育 OR 力宇教育科技", "exclude": []},
    "康軒":     {"q": "康軒 OR 康軒文教", "exclude": []},
    "南一":     {"q": "南一書局 OR 南一出版社 OR 南一文教 OR 南一教科書",
                 "exclude": ["南一中", "台南一中", "臺南一中", "南女", "南一女"]},
    "PaGamO":   {"q": "PaGamO OR pagamo", "exclude": []},
    "品學堂":   {"q": "品學堂", "exclude": []},
}

def _clean(title):
    if " - " in title:
        t, s = title.rsplit(" - ", 1)
        return t, s
    return title, ""

def collect_competitors(companies=None, days_back=30, max_per=20):
    companies = companies or COMPETITORS
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_back)
    out, seen = [], set()
    for name, cfg in companies.items():
        q = "(" + cfg["q"] + f") when:{days_back}d"
        url = GN.format(q=urllib.parse.quote(q))
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=25).read()
            items = ET.fromstring(data).findall(".//item")
        except Exception as e:
            print(f"  [competitor warn] {name}: {e}")
            continue
        kept = 0
        for it in items:
            if kept >= max_per:
                break
            raw = (it.findtext("title") or "").strip()
            title, source = _clean(raw)
            link = it.findtext("link") or ""
            if any(x in title for x in cfg["exclude"]):
                continue
            if is_stale(title):
                continue
            try:
                pub = parsedate_to_datetime(it.findtext("pubDate"))
            except Exception:
                continue
            if pub < cutoff:
                continue
            key = title[:30]
            if key in seen:
                continue
            seen.add(key)
            # 品牌詞是否直接出現在標題（用來排序，命中者較相關）
            brand_hit = any(tok.strip().lower() in title.lower()
                            for tok in re.split(r"OR", cfg["q"]))
            out.append({
                "company": name,
                "title": title,
                "source": source,
                "date": pub.strftime("%Y/%m/%d"),
                "link": link,
                "brand_hit": brand_hit,
            })
            kept += 1
        time.sleep(1.0)
    out.sort(key=lambda x: (x["date"], x["brand_hit"]), reverse=True)
    return out
