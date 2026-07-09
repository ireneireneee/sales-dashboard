# -*- coding: utf-8 -*-
"""
教育新聞監測 — K-12 升學導向 + 政策分類 + AI 標記 + 縣市標記
來源：Google News RSS（台灣繁中、限近期 when:Nd）
"""
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
import datetime, time, re
from email.utils import parsedate_to_datetime

GN = "https://news.google.com/rss/search?q={q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"

# ---- 過期內容偵測（Google News 常把舊文重新推送、蓋上近期日期）----
CUR_ROC = 115  # 民國年（2026）；每年可更新
# 年份後接「年 / 學年度」且指向 2 年以上前的事件 → 視為舊聞
_ROC_YEAR = re.compile(r"(1[0-1][0-9])\s*(?:年|學年度)")
_AD_YEAR  = re.compile(r"(20[0-2][0-9])\s*年")
# 沒有年份、但明顯過時的關鍵字（可自行增補）
STALE_HINTS = [
    # 卸任部長 / 舊制度用語
    "吳思華", "蔣偉寧", "鄭瑞城", "杜正勝", "量尺",
    # 已廢除或改名的考試制度（基測2014廢、指考2022改分科、九年一貫舊課綱）
    "基測", "國中基測", "指考", "指定科目考試", "九年一貫", "建構式數學", "一綱多本",
    # 疫情時期用語（COVID 2020–2022，會考報導常被重新推送）
    "確診", "居隔", "居家隔離", "居檢", "居家檢疫", "匡列", "疫情", "防疫",
    "戴口罩", "停課", "遠距教學", "實聯制", "社交距離",
]

def is_stale(title: str) -> bool:
    for m in _ROC_YEAR.finditer(title):
        # 「108課綱」等專有名詞例外
        seg = title[m.start():m.start() + 8]
        if "課綱" in seg or "課程綱要" in seg:
            continue
        if int(m.group(1)) <= CUR_ROC - 2:      # <=113（民國）視為舊
            return True
    for m in _AD_YEAR.finditer(title):
        if 2015 <= int(m.group(1)) <= 2024:
            return True
    return any(h in title for h in STALE_HINTS)
HDR = {"User-Agent": "Mozilla/5.0 (SchoolIntelBot news reader)"}

# 價值訊號詞（命中 = 高價值，標 🔥/⭐）
SIGNAL_WORDS = ["白皮書", "政策", "計畫", "方案", "補助", "投入", "預算", "採購",
                "招標", "標案", "建置", "導入", "上線", "簽約", "億元", "萬元",
                "增A減C", "會考", "學測", "免試入學", "生生用平板", "AI人才方舟"]

# K-12 升學導向政策判定詞（命中即歸「教育政策動向」）
POLICY_WORDS = ["政策", "白皮書", "課綱", "方案", "計畫", "施政", "議會", "預算",
                "教育部", "教育局", "教育處", "縣市", "推動", "上路", "補助",
                # 升學/學力導向
                "會考", "國中教育會考", "學測", "分科測驗", "統測", "升學",
                "免試入學", "特色招生", "適性入學", "增A減C", "減C", "精熟",
                "學力", "學習扶助", "補救教學", "課後輔導",
                # 中小學數位/AI 政策
                "生生用平板", "數位學習精進", "因材網", "AI人才方舟", "AI教育",
                "智慧校園", "數位轉型"]

# K-12 專屬 AI 政策議題（命中 → is_ai=True，標 🤖）
AI_WORDS = ["AI", "人工智慧", "生成式", "ＡＩ", "AI人才方舟", "AI教育", "AI素養",
            "智慧教育", "大語言模型", "ChatGPT", "機器學習", "AI家教", "AI助教"]

# 教育部 AI 人才方舟計畫（旗艦政策 → 最高優先，標 ⚓）
ARK_WORDS = ["AI人才方舟", "人才方舟", "方舟計畫", "ＡＩ人才方舟"]

# 排除：大專/高教/學術雜訊（本系統只做國中小/高中）
HIGHER_ED = ["大學", "科大", "科技大學", "學院", "專科", "私大", "頂大", "USR",
             "學海", "博士", "碩士", "教授", "師資培育大學", "研究所", "產學"]

# 縣市偵測：全名 + 常見簡稱（新聞標題多用簡稱，如「苗縣」「新北」「金門」）
# 依序比對，較具辨識度的樣式在前；value 為正規化後的縣市名。
COUNTY_ALIASES = [
    (["臺北市", "台北市", "北市", "北巿"], "臺北市"),
    (["新北市", "新北"], "新北市"),
    (["桃園市", "桃園", "桃市"], "桃園市"),
    (["臺中市", "台中市", "臺中", "台中", "中市"], "臺中市"),
    (["臺南市", "台南市", "臺南", "台南", "南市"], "臺南市"),
    (["高雄市", "高雄", "高市"], "高雄市"),
    (["基隆市", "基隆", "基市"], "基隆市"),
    (["新竹市", "竹市"], "新竹市"),
    (["新竹縣", "竹縣"], "新竹縣"),
    (["苗栗縣", "苗栗", "苗縣"], "苗栗縣"),
    (["彰化縣", "彰化", "彰縣"], "彰化縣"),
    (["南投縣", "南投", "投縣"], "南投縣"),
    (["雲林縣", "雲林", "雲縣"], "雲林縣"),
    (["嘉義市", "嘉市"], "嘉義市"),
    (["嘉義縣", "嘉縣"], "嘉義縣"),
    (["屏東縣", "屏東", "屏縣"], "屏東縣"),
    (["宜蘭縣", "宜蘭", "宜縣"], "宜蘭縣"),
    (["花蓮縣", "花蓮", "花縣"], "花蓮縣"),
    (["臺東縣", "台東縣", "臺東", "台東", "東縣"], "臺東縣"),
    (["澎湖縣", "澎湖", "澎縣"], "澎湖縣"),
    (["金門縣", "金門"], "金門縣"),
    (["連江縣", "馬祖"], "連江縣"),
]

def _detect_county(title):
    for aliases, canon in COUNTY_ALIASES:
        if any(a in title for a in aliases):
            return canon
    return ""

def _is_higher_ed(title):
    # 只有高教關鍵字、又沒有中小學字樣 → 視為高教雜訊
    if any(h in title for h in HIGHER_ED):
        if not any(k in title for k in ["國小", "國中", "高中", "中小學", "國民中小學",
                                        "會考", "學測", "升學", "課綱", "生生用平板"]):
            return True
    return False

def _score(title, keywords):
    return sum(w in title for w in SIGNAL_WORDS) + sum(k in title for k in keywords)

def collect_news(keywords, days_back=30, max_per_query=100, drop_higher_ed=True):
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_back)
    seen, out = set(), []
    for i in range(0, len(keywords), 5):
        batch = keywords[i:i+5]
        q = "(" + " OR ".join(batch) + f") when:{days_back}d"
        url = GN.format(q=urllib.parse.quote(q))
        try:
            req = urllib.request.Request(url, headers=HDR)
            data = urllib.request.urlopen(req, timeout=25).read()
            root = ET.fromstring(data)
        except Exception as e:
            print(f"  [news warn] {q[:20]}...: {e}")
            continue
        for it in root.findall(".//item")[:max_per_query]:
            title = (it.findtext("title") or "").strip()
            link = it.findtext("link") or ""
            src_el = it.find("{http://news.google.com/rss}source")
            if " - " in title:
                title_clean, source = title.rsplit(" - ", 1)
            else:
                title_clean = title
                source = src_el.text if src_el is not None else ""
            try:
                pub = parsedate_to_datetime(it.findtext("pubDate"))
            except Exception:
                continue
            if pub < cutoff:
                continue
            if drop_higher_ed and _is_higher_ed(title_clean):
                continue
            if is_stale(title_clean):
                continue
            k = title_clean[:30]
            if k in seen:
                continue
            seen.add(k)
            is_ark = any(w in title_clean for w in ARK_WORDS)
            is_ai = is_ark or any(w in title_clean for w in AI_WORDS)
            is_policy = any(w in title_clean for w in POLICY_WORDS) or ".gov" in link or "市府" in title_clean
            out.append({
                "title": title_clean,
                "source": source,
                "date": pub.strftime("%Y/%m/%d"),
                "link": link,
                "score": _score(title_clean, keywords) + (3 if is_ark else 0),
                "is_policy": is_policy or is_ai,
                "is_ai": is_ai,
                "is_ark": is_ark,
                "county": _detect_county(title_clean),
            })
        time.sleep(1.0)
    out.sort(key=lambda x: (x["is_ark"], x["score"], x["date"]), reverse=True)
    return out
