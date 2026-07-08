# -*- coding: utf-8 -*-
"""
AI 週報摘要 — 可切換 DeepSeek / OpenAI，皆走 OpenAI 相容介面。
沒有設 API key 時，自動退回「規則式摘要」，讓整條流程仍能跑完。
"""
import os, json

# 只改這三個環境變數就能切換供應商：
#   DeepSeek: BASE_URL=https://api.deepseek.com  MODEL=deepseek-chat  KEY=DEEPSEEK_API_KEY
#   OpenAI  : BASE_URL=https://api.openai.com/v1 MODEL=gpt-4o-mini    KEY=OPENAI_API_KEY
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com")
MODEL    = os.environ.get("LLM_MODEL", "deepseek-chat")
API_KEY  = os.environ.get("LLM_API_KEY", "")

SYSTEM = (
    "你是一位專攻國中小/高中『升學導向』教材與數位學習的 B2B 教育科技公司市場情報分析師。"
    "根據提供的政府標案與教育新聞（皆以 K-12 升學為主），寫給業務與行銷團隊看的重點摘要。"
    "特別優先：教育部『AI人才方舟計畫』的任何進展，以及各縣市的升學/學力政策（如增A減C）。"
    "要點：本週可切入的商機、AI 相關政策焦點、各縣市政策風向、"
    "哪幾筆最值得優先聯繫、以及建議的切入話術。語氣專業、精簡、可行動。"
)

def ai_summary(cases: list, news: list = None) -> str:
    news = news or []
    if not API_KEY:
        return _fallback(cases, news)
    try:
        import requests
        lines = [f"- [{c['type']}] {c['unit']}｜{c['title']}｜命中:{','.join(c['keywords'])}"
                 for c in cases[:40]]
        news_lines = [f"- {n['date']} {n['source']}：{n['title']}" for n in news[:20]]
        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": "本週命中標案：\n" + "\n".join(lines)
                    + "\n\n本週教育新聞：\n" + "\n".join(news_lines)},
            ],
            "temperature": 0.4,
        }
        r = requests.post(f"{BASE_URL}/chat/completions",
                          headers={"Authorization": f"Bearer {API_KEY}"},
                          json=payload, timeout=90)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return f"（AI 摘要失敗，改用規則式摘要：{e}）\n\n" + _fallback(cases, news)


def _fallback(cases: list, news: list = None) -> str:
    news = news or []
    opp = [c for c in cases if c["is_opportunity"]]
    sch = [c for c in opp if c["is_school"]]
    from collections import Counter
    kw = Counter(k for c in opp for k in c["keywords"])
    hot = "、".join(f"{k}({n})" for k, n in kw.most_common(5)) or "無"
    top = opp[:3]
    s = [f"本週共監測到 {len(cases)} 筆相關公告，其中 {len(opp)} 筆為進行中的招標（可切入商機），"
         f"{len(sch)} 筆直接來自學校／教育單位。",
         f"熱門主題：{hot}。", "", "建議業務優先聯繫："]
    for i, c in enumerate(top, 1):
        s.append(f"{i}. {c['unit']}｜{c['title']}（{c['type']}）")
    if not top:
        s.append("（本週無進行中招標，以下多為決標情報，可用於掌握競品動向。）")
    ark = [n for n in news if n.get("is_ark")]
    ai = [n for n in news if n.get("is_ai") and not n.get("is_ark")]
    counties = sorted({n["county"] for n in news if n.get("is_policy") and n["county"]})
    if ark:
        s += ["", "⚓ AI人才方舟計畫相關動向（旗艦政策，優先追蹤）："]
        for n in ark[:3]:
            s.append(f"- {n['county'] or '中央'}｜{n['source']}：{n['title']}")
    if ai:
        s += ["", "🤖 其他 AI 教育政策焦點："]
        for n in ai[:3]:
            s.append(f"- {n['county'] or '中央'}｜{n['title']}")
    if counties:
        s += ["", f"本週有政策動向的縣市：{'、'.join(counties)}。"]
    return "\n".join(s)
