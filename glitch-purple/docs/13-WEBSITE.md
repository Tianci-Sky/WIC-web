# 13 — 官方網站與許願閘道

> 狀態：Phase 0 規格定案；現有網站原始碼已取得（`WIC-Website`）｜擁有者：Sky｜最後更新：2026-12-16

## 1. 現況稽核

> 更新（2026-12-16）：原始碼已取得：GitHub `Tianci-Sky/WIC-Website`（本機 `wishcontract-website-v0.5`）；網站已陸續更新世界觀、團隊、新聞等內容。以下為 2026-11-28 的稽核基線。

`https://wishcontract.dpdns.org` 在 2026-11-28 基線有 11 個 URL：

| URL | 內容 | 狀態 |
|---|---|---|
| `/` | 工作室首頁、品牌、作品 | 上線 |
| `/about/` | 兩位成員、理念 | 上線 |
| `/games/` | 作品列表 | 上線 |
| `/games/glitch-purple/` | 遊戲概念頁 | 上線，內容仍是 concept |
| `/games/glitch-purple/world/` | 世界觀頁，明確說「未定案」 | 上線 |
| `/creative/` | 創作領域 | 上線 |
| `/news/` | 消息列表 | 上線 |
| `/news/studio-foundation/` | 2026-11-25 | 上線 |
| `/news/website-created/` | 2026-11-26 | 上線 |
| `/news/brand-identity-update/` | 2026-11-28 | 上線 |
| `/contact/` | 聯絡 | 上線 |

**觀察**
- 網站是繁體中文、品牌感強、設計完整；原始碼已取得，沿用現有框架與設計，不重做。
- 世界觀頁刻意不寫未定案內容——**遊戲與網站都要遵守**。
- 遊戲頁還沒有具體系統、截圖、Devlog、FAQ；這些是下一步。
- 原始碼已取得（`WIC-Website`）；W0 待辦只剩確認部署權限。

## 2. 網站的角色

| 角色 | 內容 | 對象 |
|---|---|---|
| 品牌站 | 工作室、理念、成員、創作領域 | 一般訪客 |
| 遊戲行銷 | 遊戲頁、特色、截圖、預告、Roadmap、FAQ | 玩家 |
| Devlog | 開發進度、決策、美術、技術 | 核心社群 |
| 支援 | FAQ、回報、隱私、條款 | 玩家／家長 |
| Press Kit | Logo、截圖、fact sheet、聯絡 | 媒體／創作者 |
| 許願閘道 | 遊戲伺服器呼叫的 AI API | 遊戲（server-to-server） |
| 公開 Codex | 已定案世界觀的公開子集 | 玩家／SEO |

**不是**：遊戲登入入口、玩家資料中心、交易平台、聊天室。

## 3. 技術棧決策

### 3.1 現有 repo（已取得：`WIC-Website`）
- 保留現有框架與設計；新增頁面照現有 component／style。
- 新增 `api.wishcontract.dpdns.org`（Cloudflare Worker 或同等），不把 API 放進靜態站。
- 用 GitHub Action 做 preview／deploy；保留現有 DNS。

### 3.2 若拿不到 repo（未採用，僅保留作 fallback）
- 用 Astro（靜態）重建現有 11 頁，保留 URL、SEO、品牌資產；301 舊連結。
- 設計 token 從現有網站抽取（顏色、字型、間距）；不要趁機改版。
- 重建是 W0 的 fallback，不是首選。

### 3.3 建議架構

```text
wishcontract.dpdns.org          Cloudflare Pages（靜態，現有框架）
api.wishcontract.dpdns.org      Cloudflare Worker（許願閘道、支援、公開 Codex）
  ├─ KV：快取、rate limit
  ├─ D1：許願審計（可選）、支援表單
  └─ 外部 LLM（只用 structured output）
```

- 靜態頁不執行伺服器邏輯；API 獨立子網域，方便限流與監控。
- 不在前端放任何 API key；LLM key 只放 Worker Secret。
- 若不用 Cloudflare，Worker 可換成任何 serverless（Vercel／Netlify Functions），契約不變。

## 4. 頁面規劃

### 4.1 現有頁面要更新
| 頁面 | 更新 | 優先 |
|---|---|---|
| `/games/glitch-purple/` | 從 concept 改為「開發中」；加特色、截圖、Roadmap 連結、FAQ、Play 按鈕 | P0 |
| `/games/glitch-purple/world/` | 加入已定案 Codex 子集；未定案仍留白 | P1 |
| `/news/` | 加標籤（Devlog／美術／技術／公告） | P1 |
| `/about/` | 加遊戲企劃角色、Devlog 連結 | P2 |
| `/contact/` | 加支援表單、隱私連結 | P1 |

### 4.2 新頁面
| 頁面 | 內容 | 擁有者 | 優先 |
|---|---|---|---|
| `/games/glitch-purple/features/` | 三線戰鬥、許願、學院、Codex、多人 | Sky＋Season | P0 |
| `/games/glitch-purple/roadmap/` | 公開里程碑（不給日期，只給階段） | Sky | P1 |
| `/games/glitch-purple/media/` | 截圖、預告、GIF | Season | P1 |
| `/games/glitch-purple/faq/` | 平台、費用、語言、進度 | Sky | P0 |
| `/games/glitch-purple/characters/` | 角色美術（完成後） | Season | P2 |
| `/devlog/`（或 news 標籤） | 每兩週一篇 | 共同 | P1 |
| `/press/` | Press kit、Logo、fact sheet、聯絡 | Sky | P2 |
| `/support/` | 回報、帳號、隱私、退款說明 | Sky | P0 |
| `/privacy/` | 隱私政策 | Sky＋法務 | P0 |
| `/terms/` | 服務條款 | Sky＋法務 | P0 |
| `/codex/` | 公開 Codex（可搜尋） | Season＋Sky | P2 |

### 4.3 遊戲頁內容骨架
1. Hero：遊戲名、標語、Play on Roblox（上線後）。
2. 一句話定位＋三支柱。
3. 特色卡：許願契約、三線戰鬥、學院生活、Codex、多人。
4. 媒體：3 張截圖／1 支 30 秒預告。
5. 世界觀：連到 `/world/`，只放已定案。
6. Roadmap：P0–P9 的公開版本（不給承諾日期）。
7. FAQ：免費？平台？語言？有沒有付費隨機？
8. 追蹤：Roblox 體驗頁、Devlog。

## 5. 許願閘道 API

### 5.1 端點
| Method | Path | 用途 | 認證 |
|---|---|---|---|
| `POST` | `/v1/wish/interpret` | 把願望文字轉成標籤 | Bearer＋timestamp＋nonce |
| `GET` | `/v1/health` | 健康檢查 | 無（只回 ok） |
| `GET` | `/v1/public/codex` | 公開 Codex（快取） | 無 |
| `POST` | `/v1/support/report` | 遊戲內回報（可選） | Bearer |
| `POST` | `/v1/link/start` | 帳號連結（可選） | OAuth |
| `POST` | `/v1/link/verify` | 帳號連結（可選） | OAuth |

### 5.2 認證
```http
Authorization: Bearer <WISH_GATEWAY_TOKEN>
X-WIC-Timestamp: 1760000000
X-WIC-Nonce: 8f3c...
Content-Type: application/json
```
- Token 存 Roblox Secrets（`HttpService:GetSecret`）與 Worker Secret；不在前端。
- Timestamp ±60 秒；nonce 10 分鐘內不可重複；body ≤4KB。
- Worker 檢查 `Origin` 不適用（server-to-server）；用 token＋rate limit。
- 429／5xx 時遊戲 fallback 到本地匹配；不重試超過 1 次。

### 5.3 請求／回應 schema
```json
// request
{
  "text": "我想用水，喜歡近距離戰鬥",
  "locale": "zh-Hant",
  "allowed": {
    "elements": ["water", "fire", "lightning"],
    "ranges": ["melee", "ranged", "mixed"],
    "roles": ["burst", "sustain", "control", "support"],
    "tones": ["gentle", "fierce", "mysterious", "noble"],
    "visuals": ["ocean", "flame", "storm", "light", "void"]
  }
}
```
```json
// response
{
  "element": "water",
  "range": "melee",
  "role": "sustain",
  "tone": "gentle",
  "visual": "ocean",
  "confidence": 0.82,
  "matchedAbilityIds": ["ability.water.tide"]
}
```
- 只回 allowed 的值；`confidence` 0–1；`matchedAbilityIds` 只做參考。
- 不回傳玩家可見文字、不執行模型輸出、不生成技能。
- 錯誤：`400 invalid_request`、`401 unauthorized`、`429 rate_limited`、`503 unavailable`；不回傳內部細節。

### 5.4 限流與成本
- 每位玩家（hash）5/min；每個 universe 30/min；Worker 全域 100/min。
- 快取：文字 hash → 結果 24 小時；相同輸入不呼叫模型。
- 模型 timeout 3 秒；失敗 fallback；電路斷路 10 分鐘。
- 每月成本上限 US$20；超過只走本地匹配，並發告警。
- 日誌 30 天；不記原文。

## 6. 內容同步

```text
src/shared/definitions/Codex.lua（public = true）
design/lore/*.md（canon）
        ↓ tools/export_public_codex.py（Phase 5）
data/public/codex.json
        ↓ GitHub Action（變更時）
網站 build → /codex/ 頁面 + API /v1/public/codex
```

- 只有 `public = true` 且 `canon = true` 的條目會輸出。
- 網站與遊戲用同一份資料；避免兩邊世界觀不一致。
- 未公開內容不得出現在 sitemap／搜尋。
- 圖片放 `public/assets/codex/`；壓縮 WebP。

## 7. 帳號連結（可選，Phase W3）

- 用 Roblox OAuth 2.0 Authorization Code + PKCE（public client 必須 PKCE）。
- Scope 最小：`openid profile`；只取 UserId、username、display name、頭像。
- 網站顯示「已連結」；可解除；不影響遊戲進度。
- 不在網站顯示玩家錢包、Email、生日。
- 若不做 OAuth，用遊戲內一次性代碼＋Worker 配對；但比較容易被釣魚，需清楚說明。
- 兒童／家長：不強制連結；網站不以年齡資料做廣告。

## 8. SEO、分析、效能

- 每頁有 title、description、OG image、canonical；`sitemap.xml` 更新。
- 結構化資料：`VideoGame`（名稱、平台、開發者）、`FAQPage`。
- 語言：`zh-Hant` 預設；`en` 之後加 `hreflang`。
- 分析：Cloudflare Web Analytics 或 Plausible；不用 Google Analytics（避免 cookie 同意負擔）。
- 效能：LCP <2.5s、CLS <0.1；圖片 WebP／AVIF；字型 subset。
- 無障礙：對比、鍵盤導航、alt text。
- 404／500 頁；舊 URL 301。

## 9. 安全與維運

- Worker：WAF、rate limit、body 大小、timeout、錯誤不回 stack。
- Secrets：Worker Secret＋Roblox Secret；每季輪替。
- CORS：公開 GET 可 `*`；`/v1/wish/interpret` 不需要 CORS（server-to-server）。
- 監控：健康檢查每 5 分鐘；錯誤率 >1% 告警；成本 >80% 告警。
- 備份：D1 每日匯出；KV 可重建。
- 部署：preview → smoke test → production；可一鍵回滾。
- 事故：API 掛掉時遊戲自動本地模式；網站的 Play 按鈕不受影響。

## 10. 合規

1. **不在遊戲內顯示網站 URL／站外連結**；官網只能從站外、Roblox 體驗詳情頁（Social Links，16+ 年齡驗證可見）進入。
2. 遊戲內玩家文字用 `TextService` 過濾；網站不顯示未過濾玩家文字。
3. 隱私政策／服務條款要說明：Roblox 平台資料、網站分析、AI 供應商、保留期限、聯絡方式。
4. 若未來做付費隨機：顯示機率、`PolicyService` 檢查、替代方案。
5. AI 供應商不得用玩家資料訓練；不送 UserId。
6. 網站圖片／音樂／字型要有授權。

## 11. 網站 Roadmap

| 階段 | 內容 | 產出 |
|---|---|---|
| W0 | 取得 repo（已於 2026-12-16 完成）／部署權限；稽核現站；決定保留或重建 | 可改站 |
| W1 | 更新遊戲頁、FAQ、Support、Privacy、Terms | 可對外說明 |
| W2 | Wish Gateway（Worker＋Secrets＋限流＋快取） | 遊戲可呼叫 |
| W3 | 公開 Codex 同步、Devlog 流程、Press Kit | 內容自動化 |
| W4 | OAuth 連結、帳號頁（可選） | 玩家功能 |

## 12. 驗收

- [ ] 現有 11 頁全部保留、無 404；新頁可導航。
- [ ] 遊戲頁可清楚說明「這是什麼、怎麼玩、什麼時候有」。
- [ ] `/v1/health` 200；`/v1/wish/interpret` 認證、限流、fallback 正確。
- [ ] 公開 Codex 與遊戲一致。
- [ ] 隱私／條款上線；Support 可用。
- [ ] 手機 Lighthouse ≥90；LCP <2.5s。
- [ ] 沒有在遊戲內放網站連結。

## 13. 待確認

- [x] 網站原始碼是否可取得？已取得：<https://github.com/Tianci-Sky/WIC-Website>（2026-12-16）。
- [ ] 是否保留現有主機或搬 Cloudflare？
- [ ] 是否做 `/codex/` 公開頁（SEO 好，但要維護）？
- [ ] 是否做 OAuth 連結（Phase W3）？
- [ ] 網站是否要英文版（先繁中，英文隨遊戲）？
