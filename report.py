# -*- coding: utf-8 -*-
"""產出：Markdown 週報 + Excel 商機名單（給業務打單用）"""
import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

def _week_label(days_back=30):
    t = datetime.date.today()
    return f"近 {days_back} 日（{(t - datetime.timedelta(days=days_back)):%Y/%m/%d}–{t:%Y/%m/%d}）"

def write_markdown(cases, ai_text, path, news=None, days_back=30):
    news = news or []
    opp = [c for c in cases if c["is_opportunity"]]
    intel = [c for c in cases if not c["is_opportunity"]]
    L = [f"# 學校招標商機報告　{_week_label(days_back)}", "",
         "## AI 摘要", "", ai_text, "",
         f"## 本週商機（進行中招標 {len(opp)} 筆）", ""]
    if opp:
        L += ["| 日期 | 機關 | 案名 | 公告類型 | 命中關鍵字 | 連結 |",
              "|---|---|---|---|---|---|"]
        for c in opp:
            d = f"{str(c['date'])[:4]}/{str(c['date'])[4:6]}/{str(c['date'])[6:]}"
            flag = "🏫" if c["is_school"] else ""
            L.append(f"| {d} | {flag}{c['unit']} | {c['title']} | {c['type']} | "
                     f"{'、'.join(c['keywords'])} | [看標案]({c['url']}) |")
    else:
        L.append("_本週無進行中招標。_")
    L += ["", f"## 市場情報（決標／其他 {len(intel)} 筆）", ""]
    if intel:
        L += ["| 日期 | 機關 | 案名 | 類型 |", "|---|---|---|---|"]
        for c in intel[:30]:
            d = f"{str(c['date'])[:4]}/{str(c['date'])[4:6]}/{str(c['date'])[6:]}"
            L.append(f"| {d} | {c['unit']} | {c['title']} | {c['type']} |")
    policy = [n for n in news if n.get("is_policy")]
    others = [n for n in news if not n.get("is_policy")]
    ai_focus = [n for n in policy if n.get("is_ai")]
    ark = [n for n in policy if n.get("is_ark")]

    def mk(n):
        f = "⚓" if n.get("is_ark") else ("🤖" if n.get("is_ai") else "")
        hot = "🔥" if n["score"] >= 4 else ("⭐" if n["score"] >= 2 else "")
        return f, hot

    # 旗艦：AI 人才方舟計畫
    if ark:
        L += ["", "## ⚓ 教育部 AI 人才方舟計畫（旗艦政策・最高優先）", ""]
        L += ["| 日期 | 縣市 | 來源 | 標題 |", "|---|---|---|---|"]
        for n in ark:
            L.append(f"| {n['date']} | {n['county'] or '中央'} | {n['source']} | [{n['title']}]({n['link']}) |")

    # AI 政策焦點
    L += ["", f"## 🤖 AI 教育政策焦點（{len(ai_focus)} 則）", ""]
    if ai_focus:
        L += ["| 日期 | 縣市 | 來源 | 標題 | 訊號 |", "|---|---|---|---|---|"]
        for n in ai_focus[:15]:
            _, hot = mk(n)
            L.append(f"| {n['date']} | {n['county'] or '中央'} | {n['source']} | [{n['title']}]({n['link']}) | {hot} |")
    else:
        L.append("_本週無 AI 教育政策相關動向。_")

    # 各縣市政策動向（依縣市分組）
    by_county = {}
    for n in policy:
        if n["county"]:
            by_county.setdefault(n["county"], []).append(n)
    L += ["", f"## 各縣市政策動向（{len(by_county)} 縣市）", ""]
    if by_county:
        for county, items in sorted(by_county.items(), key=lambda kv: -len(kv[1])):
            L.append(f"**{county}**（{len(items)} 則）")
            for n in items[:5]:
                f, _ = mk(n)
                L.append(f"- {f} {n['date']}　[{n['title']}]({n['link']})")
            L.append("")
    else:
        L.append("_本週無縣市層級政策新聞。_")

    # 全部政策動向（總表）
    L += ["", f"## 教育政策動向總表（{len(policy)} 則）　←商機前導指標", "",
          "| 日期 | 縣市 | 來源 | 標題 | 標記 |", "|---|---|---|---|---|"]
    for n in policy[:30]:
        f, hot = mk(n)
        L.append(f"| {n['date']} | {n['county'] or '中央'} | {n['source']} | [{n['title']}]({n['link']}) | {f}{hot} |")

    # 其他教育新聞
    L += ["", f"## 其他教育新聞（{len(others)} 則）", ""]
    if others:
        L += ["| 日期 | 來源 | 標題 |", "|---|---|---|"]
        for n in others[:15]:
            L.append(f"| {n['date']} | {n['source']} | [{n['title']}]({n['link']}) |")
    else:
        L.append("_本週無其他相關新聞。_")

    L += ["", "---", "_標案來源：政府電子採購網（openfun/g0v 公開 API）；新聞來源：Google News。商業用途請參考工程會開放資料授權。_"]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return path

def write_xlsx(cases, path):
    opp = [c for c in cases if c["is_opportunity"]]
    wb = Workbook(); ws = wb.active; ws.title = "本週商機名單"
    hdr = ["優先度", "公告日", "學校/教育", "機關名稱", "標案名稱", "公告類型",
           "命中關鍵字", "業務跟進狀態", "負責業務", "標案連結"]
    ws.append(hdr)
    head_fill = PatternFill("solid", start_color="1F4E78")
    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for i, c in enumerate(hdr, 1):
        cell = ws.cell(1, i)
        cell.font = Font(name="Arial", bold=True, color="FFFFFF", size=11)
        cell.fill = head_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    for c in opp:
        d = f"{str(c['date'])[:4]}/{str(c['date'])[4:6]}/{str(c['date'])[6:]}"
        pri = "★高" if (c["is_school"] and c["score"] >= 5) else ("高" if c["is_school"] else "中")
        ws.append([pri, d, "是" if c["is_school"] else "", c["unit"], c["title"],
                   c["type"], "、".join(c["keywords"]), "待聯繫", "", c["url"]])
    widths = [8, 12, 10, 22, 46, 16, 20, 14, 12, 40]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.font = Font(name="Arial", size=10)
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.border = border
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:J{ws.max_row}"
    wb.save(path)
    return path
