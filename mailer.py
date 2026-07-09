# -*- coding: utf-8 -*-
"""
週報 Email 自動推送
- 內文：HTML（AI 摘要 + 商機表 + 新聞表），附件：Excel 商機名單
- 設定全走環境變數，帳密不寫進程式：
    SMTP_HOST, SMTP_PORT(預設587), SMTP_USER, SMTP_PASS
    MAIL_FROM(預設=SMTP_USER), MAIL_TO(預設=irene@ehanlin.com.tw)
"""
import os, smtplib, ssl, datetime
from email.message import EmailMessage
from email.utils import formataddr

DEFAULT_TO = "irene@ehanlin.com.tw"

def _esc(s):  # 最小 HTML escape
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def build_email_html(cases, news, ai_text, days_back=30):
    opp = [c for c in cases if c["is_opportunity"]]
    news = news or []
    t = datetime.date.today()
    week = f"近 {days_back} 日　{(t - datetime.timedelta(days=days_back)):%m/%d}–{t:%m/%d}"

    def th(x): return f'<th style="padding:8px 10px;background:#1F4E78;color:#fff;text-align:left;font-size:13px;">{x}</th>'
    def td(x, c="#333"): return f'<td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:13px;color:{c};">{x}</td>'

    # 商機表
    opp_rows = ""
    for c in opp:
        d = f"{str(c['date'])[4:6]}/{str(c['date'])[6:]}"
        sch = "🏫 " if c["is_school"] else ""
        link = f'<a href="{c["url"]}" style="color:#1F4E78;">看標案</a>'
        opp_rows += ("<tr>" + td(d) + td(sch + _esc(c["unit"])) +
                     td(_esc(c["title"])) + td("、".join(c["keywords"]), "#888") +
                     td(link) + "</tr>")
    if not opp_rows:
        opp_rows = f'<tr><td colspan="5" style="padding:10px;color:#888;">本週無進行中招標。</td></tr>'

    policy = [n for n in news if n.get("is_policy")]
    others = [n for n in news if not n.get("is_policy")]
    ark = [n for n in policy if n.get("is_ark")]

    def mark(n):
        return "⚓" if n.get("is_ark") else ("🤖" if n.get("is_ai") else "")
    def hot(n):
        return "🔥" if n["score"] >= 4 else ("⭐" if n["score"] >= 2 else "")

    # 政策表（含縣市欄 + AI/方舟標記）
    def policy_rows_html(items, empty):
        rows = ""
        for n in items:
            link = f'<a href="{n["link"]}" style="color:#1F4E78;text-decoration:none;">{_esc(n["title"])}</a>'
            county = n["county"] or "中央"
            rows += ("<tr>" + td(n["date"][5:]) +
                     td(f'<b style="color:#c0392b;">{county}</b>' if n["county"] else td_plain(county)) +
                     td(_esc(n["source"]), "#888") +
                     td(f'{mark(n)}{hot(n)} {link}') + "</tr>")
        return rows or f'<tr><td colspan="4" style="padding:10px;color:#888;">{empty}</td></tr>'
    def td_plain(x): return x
    def other_rows_html(items, empty):
        rows = ""
        for n in items:
            link = f'<a href="{n["link"]}" style="color:#1F4E78;text-decoration:none;">{_esc(n["title"])}</a>'
            rows += "<tr>" + td(n["date"][5:]) + td(_esc(n["source"]), "#888") + td(link) + "</tr>"
        return rows or f'<tr><td colspan="3" style="padding:10px;color:#888;">{empty}</td></tr>'

    policy_rows = policy_rows_html(policy[:15], "本週無政策相關動向。")
    other_rows  = other_rows_html(others[:10], "本週無其他相關新聞。")

    # AI 人才方舟計畫置頂區塊
    ark_html = ""
    if ark:
        items = "".join(
            f'<div style="margin:6px 0;font-size:13px;">'
            f'<span style="color:#c0392b;">{n["county"] or "中央"}</span>　'
            f'<a href="{n["link"]}" style="color:#1F4E78;text-decoration:none;">{_esc(n["title"])}</a>'
            f'<span style="color:#999;">（{_esc(n["source"])}）</span></div>' for n in ark)
        ark_html = (
            '<div style="background:#FFF4E5;border:1px solid #F0B37E;border-radius:6px;'
            'padding:12px 16px;margin:16px 0;">'
            '<div style="font-weight:bold;color:#B35900;font-size:15px;">⚓ 教育部 AI 人才方舟計畫（旗艦政策）</div>'
            f'{items}</div>')

    ai_html = _esc(ai_text).replace("\n", "<br>")
    return f"""\
<div style="font-family:'Microsoft JhengHei',Arial,sans-serif;max-width:760px;margin:auto;color:#222;">
  <div style="background:#1F4E78;color:#fff;padding:18px 22px;border-radius:8px 8px 0 0;">
    <div style="font-size:20px;font-weight:bold;">學校招標商機週報</div>
    <div style="font-size:13px;opacity:.85;">{week}　｜　商機 {len(opp)} 筆・新聞 {len(news)} 則</div>
  </div>
  <div style="border:1px solid #e5e5e5;border-top:none;padding:20px 22px;border-radius:0 0 8px 8px;">
    <div style="background:#F4F7FB;border-left:4px solid #1F4E78;padding:14px 16px;border-radius:4px;font-size:14px;line-height:1.7;">
      <b>AI 摘要</b><br>{ai_html}
    </div>
    <h3 style="margin:24px 0 8px;font-size:16px;color:#1F4E78;">本週商機（進行中招標）</h3>
    <table style="width:100%;border-collapse:collapse;">
      <tr>{th("日期")}{th("機關")}{th("案名")}{th("關鍵字")}{th("連結")}</tr>
      {opp_rows}
    </table>
    {ark_html}
    <h3 style="margin:24px 0 8px;font-size:16px;color:#1F4E78;">教育政策動向（{len(policy)} 則）<span style="font-size:12px;color:#c0392b;">　←商機前導指標（⚓方舟 🤖AI）</span></h3>
    <table style="width:100%;border-collapse:collapse;">
      <tr>{th("日期")}{th("縣市")}{th("來源")}{th("標題")}</tr>
      {policy_rows}
    </table>
    <h3 style="margin:24px 0 8px;font-size:16px;color:#1F4E78;">其他教育新聞（{len(others)} 則）</h3>
    <table style="width:100%;border-collapse:collapse;">
      <tr>{th("日期")}{th("來源")}{th("標題")}</tr>
      {other_rows}
    </table>
    <p style="margin-top:20px;font-size:12px;color:#999;">
      完整商機名單見附件 Excel。標案來源：政府電子採購網；新聞來源：Google News。<br>
      本信由「學校招標與市場情報自動監測官」自動產生。
    </p>
  </div>
</div>"""

def send_report(html, subject=None, attachments=None, to=None):
    host = os.environ.get("SMTP_HOST")
    user = os.environ.get("SMTP_USER")
    pw   = os.environ.get("SMTP_PASS")
    port = int(os.environ.get("SMTP_PORT", "587"))
    sender = os.environ.get("MAIL_FROM", user or "")
    to = to or os.environ.get("MAIL_TO", DEFAULT_TO)
    if not (host and user and pw):
        raise RuntimeError("缺少 SMTP 設定：請設定 SMTP_HOST / SMTP_USER / SMTP_PASS 環境變數")

    subject = subject or f"【商機週報】{datetime.date.today():%Y/%m/%d} 學校招標與市場情報"
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = formataddr(("市場情報監測官", sender))
    msg["To"] = to
    msg.set_content("此信為 HTML 格式，請用支援 HTML 的信箱檢視。")
    msg.add_alternative(html, subtype="html")

    for path in (attachments or []):
        with open(path, "rb") as f:
            data = f.read()
        fname = os.path.basename(path)
        msg.add_attachment(
            data, maintype="application",
            subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=fname)

    ctx = ssl.create_default_context()
    if port == 465:
        with smtplib.SMTP_SSL(host, port, context=ctx, timeout=30) as s:
            s.login(user, pw); s.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=30) as s:
            s.starttls(context=ctx); s.login(user, pw); s.send_message(msg)
    return to
