# -*- coding: utf-8 -*-
"""主程式：一鍵產出本週學校招標商機週報 + Excel 名單"""
import datetime
from monitor import collect
from news_monitor import collect_news
from summarizer import ai_summary
from report import write_markdown, write_xlsx
from mailer import build_email_html, send_report
from dashboard import build_dashboard
from competitor_monitor import collect_competitors
from date_verify import filter_old
import os, datetime as _dt

# === 監測設定（依你的產品線調整）===
KEYWORDS = [
    # 升學/學力導向
    "會考", "學測", "適性測驗", "線上測驗", "診斷測驗", "題庫", "模擬考",
    "學習扶助", "補救教學", "增A減C",
    # 中小學數位/AI
    "數位學習", "適性學習", "學習平台", "教學平台", "因材網",
    "生生用平板", "智慧校園", "生成式AI 教學",
]
# 新聞關鍵字（趨勢面，通常比標案更早出現）
NEWS_KEYWORDS = [
    "國中會考", "高中升學", "學習扶助", "增A減C", "生生用平板",
    "中小學 數位學習", "國中小 智慧校園", "因材網",
]
# 政策關鍵字（中央 + 各縣市 K-12 升學/數位政策 → 商機前導指標）
POLICY_KEYWORDS = [
    # 旗艦：教育部 AI 人才方舟計畫（115-118年、117.55億）
    "AI人才方舟計畫", "教育部 AI人才方舟", "AI方舟 中小學",
    # 升學/學力政策（含縣市增A減C）
    "增A減C", "會考 減C", "國中教育會考 政策", "免試入學", "適性入學",
    # 中小學數位/AI 政策
    "生生用平板", "數位學習精進方案", "教育部 因材網", "中小學 AI教育",
    # 縣市教育政策
    "縣市 教育政策 國中小", "地方政府 生生用平板", "教育局 升學 政策",
]
DAYS_BACK = 30         # 監測近幾天（改成近一個月）
PAGES_PER_KW = 2       # 一個月範圍，多抓一頁確保涵蓋

def main():
    print("擷取中…")
    cases = collect(KEYWORDS, days_back=DAYS_BACK, pages_per_kw=PAGES_PER_KW)
    print(f"命中 {len(cases)} 筆（商機 {sum(c['is_opportunity'] for c in cases)} 筆）")
    print("擷取教育新聞與政策…")
    news = collect_news(NEWS_KEYWORDS + POLICY_KEYWORDS, days_back=DAYS_BACK)
    n_pol = sum(x["is_policy"] for x in news)
    print(f"新聞 {len(news)} 則（其中政策動向 {n_pol} 則）")
    print("擷取同業動態…")
    competitors = collect_competitors(days_back=DAYS_BACK)
    print(f"同業新聞 {len(competitors)} 則")

    # 真實日期驗證：濾掉被 Google 重新推送的舊文（可用 VERIFY_DATES=0 關閉）
    if os.environ.get("VERIFY_DATES", "1") != "0":
        print("驗證教育新聞真實日期…")
        news = filter_old(news, days_back=DAYS_BACK)
        print("驗證同業新聞真實日期…")
        competitors = filter_old(competitors, days_back=DAYS_BACK)
    print("產生 AI 摘要…")
    summary = ai_summary(cases, news)
    stamp = datetime.date.today().strftime("%Y%m%d")
    md = write_markdown(cases, summary, f"weekly_report_{stamp}.md", news, days_back=DAYS_BACK)
    xl = write_xlsx(cases, f"lead_list_{stamp}.xlsx")

    # --- 每日網頁儀表板（發佈到 GitHub Pages）---
    site = build_dashboard(cases, news, summary, "site/index.html", competitors=competitors, days_back=DAYS_BACK)
    print("儀表板已產生：", site)

    # --- Email 推送（預設每週一寄，看板則每天更新）---
    html = build_email_html(cases, news, summary, days_back=DAYS_BACK)
    with open(f"email_preview_{stamp}.html", "w", encoding="utf-8") as f:
        f.write(html)
    is_monday = _dt.date.today().weekday() == 0
    want_email = os.environ.get("EMAIL_EVERYDAY") == "1" or is_monday
    if os.environ.get("SMTP_HOST") and want_email:
        to = send_report(html, attachments=[xl])
        print(f"已寄出週報至 {to}")
    elif os.environ.get("SMTP_HOST"):
        print("（今天非週一，略過寄信；看板仍已更新。設 EMAIL_EVERYDAY=1 可每天寄）")
    else:
        print("（未設定 SMTP，僅產生 email 預覽與看板）")
    print("完成：", md, "｜", xl, "｜", site)

if __name__ == "__main__":
    main()
