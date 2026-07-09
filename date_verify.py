# -*- coding: utf-8 -*-
"""真實發佈日期驗證
Google News RSS 常把舊文重新推送、蓋上近期日期。這裡把 Google 轉址還原成
原始網址、讀出文章真正的發佈日期，據此濾掉超過監測範圍的舊文。

- 只在「確定文章是舊的」時才移除；無法取得日期者一律保留（不誤殺）。
- 用 JSON 快取，之後每天只驗證新出現的連結，速度快、也不會狂打 Google。
"""
import re, json, os, time, datetime
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from googlenewsdecoder import gnewsdecoder
except Exception:
    gnewsdecoder = None

HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
_DATE_PATS = [
    r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})',
    r'property="article:published_time"\s+content="(\d{4}-\d{2}-\d{2})',
    r'article:published_time"[^>]*content="(\d{4}-\d{2}-\d{2})',
    r'name="pubdate"[^>]*content="(\d{4}-\d{2}-\d{2})',
    r'itemprop="datePublished"[^>]*content="(\d{4}-\d{2}-\d{2})',
]

def _extract_date(html):
    for p in _DATE_PATS:
        m = re.search(p, html)
        if m:
            return m.group(1)
    return None

def _resolve_one(gurl):
    """回傳 'YYYY-MM-DD' 或 None"""
    if gnewsdecoder is None:
        return None
    try:
        r = gnewsdecoder(gurl, interval=0)
        if not r.get("status"):
            return None
        url = r.get("decoded_url")
        if not url:
            return None
        html = requests.get(url, headers=HDR, timeout=12).text
        return _extract_date(html)
    except Exception:
        return None


def filter_old(items, days_back=30, cache_path="date_cache.json",
               max_workers=6, budget_sec=180):
    """移除真實日期超過 days_back 的項目；無法判定者保留。
    items 需含 'link'（Google News 連結）與 'date'。就地加上 'real_date'。"""
    cutoff = (datetime.date.today() - datetime.timedelta(days=days_back)).strftime("%Y-%m-%d")

    cache = {}
    if os.path.exists(cache_path):
        try:
            cache = json.load(open(cache_path, encoding="utf-8"))
        except Exception:
            cache = {}

    todo = [it for it in items if it.get("link") and it["link"] not in cache]
    start = time.time()
    if todo and gnewsdecoder is not None:
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futs = {ex.submit(_resolve_one, it["link"]): it["link"] for it in todo}
            for f in as_completed(futs):
                link = futs[f]
                cache[link] = f.result()          # 可能是 None（記起來避免重試）
                if time.time() - start > budget_sec:
                    break
    try:
        json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass

    kept = []
    dropped = 0
    for it in items:
        rd = cache.get(it.get("link"))
        it["real_date"] = rd
        if rd and rd < cutoff:            # 確定是舊文才丟
            dropped += 1
            continue
        kept.append(it)
    print(f"  日期驗證：移除確定過期 {dropped} 則（保留 {len(kept)}）")
    return kept
