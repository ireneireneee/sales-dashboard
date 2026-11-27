# -*- coding: utf-8 -*-
"""
學校招標商機監測 — 資料擷取與過濾核心
資料來源：政府電子採購網（透過 openfun/g0v 公開 API）
"""
import requests, time, datetime, re
from urllib.parse import quote

API = "https://pcc-api.openfun.app/api/searchbytitle"
HEADERS = {"User-Agent": "SchoolIntelBot/1.0 (market-research; contact:you@company.com)"}

def pcc_official_url(rec):
    """政府電子採購網官方公告頁：用 date + filename 經官方 redirectPublic 導到
    對應的公告（招標／決標／無法決標各自正確）。"""
    fn = rec.get("filename", "")
    ds = str(rec.get("date", ""))
    if fn and ds:
        return ("https://web.pcc.gov.tw/prkms/tender/common/noticeDate/"
                "redirectPublic?ds=%s&fn=%s.xml" % (ds, fn))
    b = rec.get("brief", {})  # 極少數缺資料時才退回搜尋
    return "https://www.google.com/search?q=" + quote((b.get("title", "") + " " + rec.get("unit_name", "")).strip())


# --- 招標類型（= 可切入的商機） vs 其他（= 市場情報） ---
TENDER_TYPES = ("公開招標", "公開取得", "報價單", "企劃書", "限制性招標", "邀標", "選擇性招標")

def is_opportunity(type_str: str) -> bool:
    """招標中 = 商機；決標/無法決標/定期彙送 = 情報"""
    return any(t in type_str for t in TENDER_TYPES)

# --- 判斷是否為教育/學校單位 ---
# 只認國中小/高中職與教育行政機關；大專院校不在服務範圍
SCHOOL_HINTS = ["國小", "國民小學", "國中", "國民中學", "國民中小學", "高中",
                "高級中", "完全中學", "實驗高中", "實驗國中", "實驗小學", "附小",
                "附中", "高工", "高商", "家商", "高農", "高級中等學校",
                "教育局", "教育處", "教育部", "課發", "教網中心", "縣立", "市立"]
HIGHER_ED_UNIT = ["大學", "科技大學", "科大", "學院", "專科", "技術學院", "研究院"]
def is_school(unit_name: str) -> bool:
    if any(h in unit_name for h in HIGHER_ED_UNIT) and not any(
        k in unit_name for k in ["附中", "附小", "附設實驗", "附屬"]):
        return False   # 大專院校排除（附中/附小除外）
    return any(h in unit_name for h in SCHOOL_HINTS)

# --- 教育主題訊號（標題含這些才算與教育數位化相關） ---
EDU_TOPIC = ["會考", "學測", "升學", "測驗", "評量", "題庫", "診斷", "模擬考",
             "補救教學", "學習扶助", "課後", "輔導", "增A減C", "適性",
             "數位學習", "學習平台", "教學平台", "因材網", "生生用平板",
             "生成式", "AI", "素養", "教材", "學習歷程", "智慧校園"]

def matches_edu_topic(title: str) -> bool:
    return any(t in title for t in EDU_TOPIC)

# --- 排除雜訊（醫院/醫療/軍警工程等，除非本身是教育單位） ---
NOISE = ["醫院", "醫學", "水晶體", "支架", "導管", "衛生福利部", "榮民總", "血管",
         "麻醉", "手術", "藥局", "護理", "疫苗", "警察", "消防", "汙水", "廢水",
         "電梯", "空調工程", "道路", "路燈", "水利", "地磅",
         "大學", "科技大學", "科大", "專科", "技術學院", "研究所", "營養午餐",
         "團膳", "午餐", "廚工", "冷氣", "遊具", "球場", "圍牆", "廁所"]
def is_noise(unit_name: str, title: str) -> bool:
    if is_school(unit_name):
        return False
    return any(n in unit_name or n in title for n in NOISE)


def fetch_keyword(keyword: str, pages: int = 1) -> list:
    """抓單一關鍵字（結果依日期新到舊，抓前幾頁即涵蓋近期）"""
    out = []
    for p in range(1, pages + 1):
        try:
            r = requests.get(API, params={"query": keyword, "page": p},
                             headers=HEADERS, timeout=30)
            r.raise_for_status()
            data = r.json()
        except Exception as e:
            print(f"  [warn] {keyword} p{p}: {e}")
            break
        recs = data.get("records", [])
        if not recs:
            break
        out.extend(recs)
        if p < pages:
            time.sleep(1.2)   # 當個負責任的爬蟲，別打爆對方
    return out


def collect(keywords, days_back=30, pages_per_kw=1):
    """跨關鍵字擷取 → 去重 → 依日期與相關度過濾"""
    cutoff = int((datetime.date.today() - datetime.timedelta(days=days_back)).strftime("%Y%m%d"))
    cases = {}   # (unit_id, job_number) -> case dict
    for kw in keywords:
        for rec in fetch_keyword(kw, pages_per_kw):
            key = (rec["unit_id"], rec["job_number"], rec["date"])
            b = rec.get("brief", {})
            c = cases.setdefault(key, {
                "date": rec["date"],
                "type": b.get("type", ""),
                "title": b.get("title", ""),
                "unit": rec.get("unit_name", ""),
                "url": pcc_official_url(rec),
                "detail_url": rec.get("tender_api_url", ""),
                "keywords": set(),
            })
            c["keywords"].add(kw)
        time.sleep(0.8)

    results = []
    for c in cases.values():
        if c["date"] < cutoff:
            continue
        if is_noise(c["unit"], c["title"]):
            continue
        sch = is_school(c["unit"])
        if not (sch or matches_edu_topic(c["title"])):
            continue  # 與教育數位化無關 → 丟掉
        c["is_opportunity"] = is_opportunity(c["type"])
        c["is_school"] = sch
        c["score"] = (len(c["keywords"]) + (2 if sch else 0) +
                      (2 if c["is_opportunity"] else 0))
        c["keywords"] = sorted(c["keywords"])
        results.append(c)
    results.sort(key=lambda x: (x["is_opportunity"], x["score"], x["date"]), reverse=True)
    return results
