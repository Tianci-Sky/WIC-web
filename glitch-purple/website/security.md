# 網站安全規格

> 狀態：Phase 0 定案｜擁有者：Sky｜最後更新：2026-11-28

## 1. 威脅模型

| 威脅 | 影響 | 對策 |
|---|---|---|
| 未授權呼叫許願 API | 成本被刷 | Bearer token、timestamp、nonce、限流 |
| 重放請求 | 重複扣成本 | ±60 秒窗口、nonce 10 分鐘 |
| 大量請求／DDoS | 服務掛掉 | Cloudflare WAF、rate limit、成本上限 |
| Prompt injection | 模型回傳惡意內容 | 只回 schema、白名單、玩家文字視為資料 |
| 個資外洩 | 隱私／法規 | 不送 UserId、不記原文、30 天日誌 |
| XSS（網站） | 玩家帳號風險 | 輸出轉義、CSP、Markdown 白名單 |
| Secret 外洩 | 成本／資料 | Worker Secret、輪替、最小權限 |
| 供應商濫用 | 訓練／保留 | 合約、關閉訓練、region 選擇 |
| 支援表單濫用 | 垃圾訊息 | Turnstile、限流、長度限制 |

## 2. 認證

```http
Authorization: Bearer <WISH_GATEWAY_TOKEN>
X-WIC-Timestamp: 1760000000
X-WIC-Nonce: 8f3c2a...
Content-Type: application/json
```

- Token 只存 Roblox Secrets 與 Worker Secret；不在前端、不在 Git。
- Timestamp ±60 秒；nonce 10 分鐘內不可重複（KV）。
- Body ≤4KB；Content-Type 必須 `application/json`。
- 失敗回 `401`，不說明原因；記 hash 與 IP 供限流。
- 每季輪替；外洩時立即撤銷並更新兩邊。

## 3. 限流

| 範圍 | 限制 |
|---|---|
| 每位玩家（hash） | 5 次/分鐘 |
| 每個 universe | 30 次/分鐘 |
| 全域 | 100 次/分鐘 |
| 支援表單 | 3 次/小時/IP |
| 公開 Codex | 60 次/分鐘/IP |

- 用 KV 計數＋TTL；超限 `429` 並回 `Retry-After`。
- 遊戲端遇到 429 直接 fallback，不重試。
- 成本上限：每月 US$20；80% 告警、100% 只走本地匹配。

## 4. 輸入／輸出

- 輸入：JSON schema 驗證；拒絕未知欄位、過長、非字串、控制字元。
- 玩家文字：長度 ≤60、UTF-8、去除 URL／email／電話（正則）。
- 送 LLM 前：system prompt 固定、玩家文字放 user message、不做字串拼接指令。
- 輸出：只接受 `element/range/role/tone/visual/confidence/matchedAbilityIds`；枚舉／數字範圍檢查；不接受自由文字。
- 模型回傳不合格 → `502` 或本地 fallback；不要把模型原文回給遊戲。
- 不在回應中帶內部 ID、prompt、token、stack。

## 5. Secrets

| Secret | 位置 | 用途 |
|---|---|---|
| `WISH_GATEWAY_TOKEN` | Roblox Secrets／Worker Secret | 遊戲→Worker 認證 |
| `LLM_API_KEY` | Worker Secret | 模型呼叫 |
| `SUPPORT_WEBHOOK` | Worker Secret | 支援通知（可選） |
| `TURNSTILE_SECRET` | Worker Secret | 支援表單（可選） |

- 不在 `wrangler.toml` 寫明文；用 `wrangler secret put`。
- 本機用 `.dev.vars`（已 gitignore）。
- 不在日誌印出 Secret；Worker 的 `console.log` 只印 requestId／狀態。

## 6. CORS 與 HTTP

- `/v1/health`、`/v1/public/codex`：`Access-Control-Allow-Origin: *`（GET）。
- `/v1/wish/interpret`：不需要 CORS（server-to-server）；不要開 `*`。
- 只允許 `POST`／`GET`；其他 405。
- 安全標頭：`X-Content-Type-Options: nosniff`、`Referrer-Policy`、`Content-Security-Policy`（網站）。
- 網站：HSTS、CSP、圖片來源限制；Markdown 渲染用白名單。

## 7. 日誌與保留

- 每次請求記：requestId、時間、狀態、延遲、文字 hash、confidence、是否 fallback；**不記原文**。
- 保留 30 天；聚合統計可長期保留。
- 錯誤日誌不含 token、body、玩家文字。
- 可用 `wrangler tail` 即時看；正式不長期開。

## 8. LLM 供應商

- 關閉訓練（若供應商提供）。
- 資料處理地區：依供應商；在隱私政策說明。
- Timeout 3 秒；max tokens 200；temperature 0.2。
- 模型可替換：Worker 用 provider adapter；本地 fallback 不依賴模型。
- 不在遊戲客戶端直接呼叫任何 LLM。

## 9. 事故處理

| 情況 | 處理 |
|---|---|
| Token 外洩 | 撤銷、輪替、檢查用量、必要時停 API |
| 成本暴增 | 降限流、開本地模式、告警 |
| 模型回傳異常 | 停用模型、fallback、修 prompt／schema |
| DDoS | Cloudflare 防護、提高快取、暫時關 API |
| 支援表單垃圾 | Turnstile、封 IP、人工清理 |
| 隱私事件 | 停止收集、通知、修正、記錄 |

## 10. 驗收

- [ ] 未帶 token → 401；錯 timestamp → 401；重放 nonce → 401。
- [ ] 超過限流 → 429；遊戲 fallback。
- [ ] 模型回傳非法 JSON → 502／fallback；不顯示原文。
- [ ] 日誌無原文、無 token。
- [ ] Secret 不在 Git／前端。
- [ ] 成本上限可停用 API。
- [ ] 網站 CSP／HSTS 生效。

## 11. 待確認

- [ ] 用 Cloudflare 或其他 serverless？
- [ ] 是否做 Turnstile？
- [ ] 日誌保留 30 天或 90 天？
- [ ] 是否要 WAF 自訂規則？
- [ ] 是否要 IP allowlist（Roblox 出口 IP 不固定，可能不可行）。
