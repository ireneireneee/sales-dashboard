# 學校招標與市場情報自動監測官

每天自動監測政府電子採購網的 K-12 升學標案 + 教育政策新聞，
用 AI 摘要，並產生：
1. **每日網頁看板**（發佈到 GitHub Pages，開網址就能看）
2. 每週 Email 週報（HTML 內文 + Excel 商機名單附件，預設週一寄）

## 近一個月資料 + 收藏 + 同業動態（新）
- **監測範圍**：已改為近 30 天（`run.py` 的 `DAYS_BACK = 30`）。
- **我的收藏**：看板每則右上角的 ☆ 可收藏，存在你的瀏覽器（localStorage），
  **不受一個月範圍限制**、看板每天重建也不會消失（換裝置或清瀏覽器資料才會清空）。
- **同業動態**：獨立分頁，依公司比較。可增減同業——編輯 `competitor_monitor.py`
  的 `COMPETITORS` 字典即可（含避免同名雜訊的排除詞，例如「南一」排除「台南一中」）。
  目前預設：力宇教育、康軒、南一、PaGamO、品學堂。

## 🖥️ 網頁看板（每天上去看）
由 GitHub Actions 每天自動重建、發佈到 GitHub Pages，零伺服器、免費。

### 啟用步驟
1. 建 repo、推上所有檔案（含 `.github/`）。
2. **Settings → Pages → Build and deployment → Source 選「GitHub Actions」**。
3. 到 **Settings → Secrets and variables → Actions** 新增 SMTP／LLM secrets（見下）。
4. 到 **Actions → 每日商機情報看板 → Run workflow** 手動跑一次。
5. 完成後看板網址為 **`https://<你的帳號>.github.io/<repo名>/`**，把它加書籤每天看。
6. 之後每天台北時間早上 8:00 自動更新。

看板功能：商機／方舟計畫／AI 政策／各縣市／其他新聞分頁切換、關鍵字即時搜尋、縣市籌碼篩選。

## 快速開始
```bash
pip install -r requirements.txt
python run.py   # 產出 site/index.html（看板）、weekly_report_*.md、lead_list_*.xlsx
```

## 接上 AI 摘要（DeepSeek 或 OpenAI，二選一）
沒設 key 也能跑（會用規則式摘要）。要用 AI 潤稿就設環境變數：
```bash
# DeepSeek
export LLM_BASE_URL=https://api.deepseek.com
export LLM_MODEL=deepseek-chat
export LLM_API_KEY=sk-xxxx
# OpenAI（改成）
# export LLM_BASE_URL=https://api.openai.com/v1
# export LLM_MODEL=gpt-4o-mini
```

## 自動寄 Email（寄到 irene@ehanlin.com.tw）
收件人已預設為 irene@ehanlin.com.tw（在 mailer.py 的 DEFAULT_TO，可用 MAIL_TO 覆蓋）。
沒設 SMTP 時，程式只會產生 `email_preview_YYYYMMDD.html` 讓你先檢查外觀；
設好下列環境變數後執行 `python run.py` 就會自動把「HTML 週報 + Excel 附件」寄出。

### 方式 A：Google Workspace / Gmail（最快）
需先到 Google 帳戶開「應用程式密碼」（兩步驟驗證開啟後才有）。
```bash
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=你的寄件信箱@ehanlin.com.tw   # 若 ehanlin 用 Google Workspace
export SMTP_PASS=剛產生的16碼應用程式密碼
export MAIL_FROM=$SMTP_USER
# MAIL_TO 已預設 irene@ehanlin.com.tw，要多人就用逗號分隔覆蓋：
# export MAIL_TO="irene@ehanlin.com.tw, sales@ehanlin.com.tw"
```

### 方式 B：公司自有郵件主機
向 IT 要 SMTP 主機/連接埠/帳密，填入上面同樣的變數即可（465 走 SSL、587 走 STARTTLS，程式會自動判斷）。

### 方式 C：正式營運建議（送達率最穩）
用 SendGrid / Amazon SES / Resend 等寄信服務，把它們給的 SMTP 主機與金鑰填入即可，避免被當垃圾信。

## 用 GitHub Actions 每週自動跑（免伺服器、免費）

不用自己養機器，把程式放上 GitHub 就會依排程自動執行、寄信、並保存週報。

### 步驟
1. 在 GitHub 建一個 **private repo**，把本專案所有檔案（含 `.github/` 資料夾）推上去。
2. 進 repo → **Settings → Secrets and variables → Actions → New repository secret**，
   逐一新增下列 secrets：

   | 名稱 | 值 | 必填 |
   |---|---|---|
   | `SMTP_HOST` | 例：smtp.gmail.com | ✅ |
   | `SMTP_PORT` | 587（SSL 用 465） | 選填 |
   | `SMTP_USER` | 寄件信箱，例：bot@ehanlin.com.tw | ✅ |
   | `SMTP_PASS` | 應用程式密碼／SMTP 金鑰 | ✅ |
   | `MAIL_FROM` | 同 SMTP_USER 即可 | 選填 |
   | `MAIL_TO` | irene@ehanlin.com.tw（多人用逗號分隔） | 選填 |
   | `LLM_BASE_URL` | https://api.deepseek.com | 選填 |
   | `LLM_MODEL` | deepseek-chat | 選填 |
   | `LLM_API_KEY` | DeepSeek／OpenAI 金鑰 | 選填 |

   （LLM 三項不填也能跑，只是摘要改用規則式版本。）
3. 進 **Actions** 分頁 → 選「學校招標商機週報」→ 按 **Run workflow** 立即測試。
   成功後 Irene 就會收到信；週報與名單也會存在該次執行的 **Artifacts** 供下載（保留 90 天）。
4. 之後就會自動在**每週一台北時間早上 8:00** 執行（workflow 檔內的 `cron: "0 0 * * 1"`）。

### 小提醒
- GitHub Actions 的 cron 用 **UTC** 時間；台北 08:00 = UTC 00:00，已幫你換算好。
- 排程在 GitHub 高負載時可能延遲數分鐘，屬正常。
- **repo 連續 60 天沒有任何 commit，排程會被自動停用**；偶爾推個小更新，或改用付費排程服務即可。

## 調整監測範圍
- 標案關鍵字：編輯 `run.py` 的 `KEYWORDS`（過濾規則在 `monitor.py`）。
- 新聞關鍵字：編輯 `run.py` 的 `NEWS_KEYWORDS`；訊號詞（白皮書/預算/採購…）在 `news_monitor.py` 的 `SIGNAL_WORDS`。

## 監測定位：國中小／高中・升學導向
本系統已聚焦 K-12 升學市場，並自動排除大專院校與非教學類（午餐/工程等）雜訊。
- 標案關鍵字（`run.py` 的 `KEYWORDS`）：會考、學測、模擬考、題庫、學習扶助、增A減C、因材網、生生用平板…
- 政策關鍵字（`run.py` 的 `POLICY_KEYWORDS`）：涵蓋中央與各縣市升學/數位政策。

### 特別標記
- ⚓ **教育部 AI 人才方舟計畫**（115–118年、117.55億）：旗艦政策，任何相關新聞自動置頂、最高優先。
- 🤖 **AI 教育政策**：所有 AI 相關政策議題自動標記，並彙整成「AI 教育政策焦點」專區。
- **各縣市政策動向**：自動辨識 22 縣市（含簡稱），依縣市分組，方便掌握如「增A減C」等地方政策風向。

調整範圍：政策/AI/縣市判定詞都在 `news_monitor.py`（`POLICY_WORDS`、`AI_WORDS`、`ARK_WORDS`、`COUNTY_ALIASES`）。


## 真實日期驗證（根治「舊聞被重新推送」）
Google News 常把多年前的舊文重新推送、蓋上近期日期，光靠關鍵字擋不完（尤其同業的舊爭議）。
系統會把每則新聞的 Google 轉址還原成原始網址、讀出文章**真正的發佈日期**，超過監測範圍就移除；
讀不到日期者一律保留（不誤殺）。
- 由 `date_verify.py` 處理，套用於教育新聞與同業新聞（標案來自採購網、日期本就精確，不需驗證）。
- 有 `date_cache.json` 快取：第一次跑較慢（要驗證全部），之後每天只驗證新出現的連結。
  GitHub Actions 已用 `actions/cache` 保存快取。
- 想關閉：把 repo secret `VERIFY_DATES` 設為 `0`。

## 過期內容偵測
Google News 有時會把舊文章重新推送、蓋上近期日期。系統以 `news_monitor.py` 的 `is_stale()` 過濾：標題出現 2 年以上前的年份（民國≤113／西元≤2024）的會考、入學等事件即濾除，但保留「108課綱」等現行專有名詞。每年可更新 `CUR_ROC` 值；年份較舊但無年份標示的少數舊文，可加到 `STALE_HINTS`。

## 兩個資料源
- 標案：政府電子採購網（openfun/g0v API）——已發生的採購需求。
- 新聞：Google News RSS（限台灣繁中、`when:7d`）——政策/趨勢面，通常比標案更早出現，用來預判未來預算與商機。

舊版調整說明：編輯 `run.py` 的 `KEYWORDS`。過濾/排除雜訊的規則在 `monitor.py`
（`SCHOOL_HINTS` 判斷是否學校、`NOISE` 排除醫院軍警等、`EDU_TOPIC` 教育主題）。

## 資料來源與合規
- 資料來自政府電子採購網，透過 openfun/g0v 公開 API（已開放 CORS）。
- 該服務因 AI 爬蟲流量過大已加 Cloudflare 防護，請節制頻率（本程式每次呼叫間有 sleep）。
- **商業用途**建議改用工程會官方開放資料集，授權較明確。
