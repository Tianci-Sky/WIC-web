# 網站規格 — wishcontract.dpdns.org

> 狀態：Phase 0 規格；現有網站原始碼已取得（`WIC-Website`）  
> 擁有者：Sky Tianci｜最後更新：2026-12-16

## 1. 現況

- 線上網站：<https://wishcontract.dpdns.org>
- 原始碼：<https://github.com/Tianci-Sky/WIC-Website>（本機 `wishcontract-website-v0.5`，含 `out/` 靜態輸出）。
- 2026-11-28 基線有 11 個 URL：首頁、About、Games、Glitch Purple、World、Creative、News（3 篇）、Contact；其後已陸續新增世界觀、團隊、新聞等內容。
- 繁體中文、品牌完整、設計已上線；**不要無故重做**，沿用現有框架與設計。
- 遊戲頁仍是 concept；世界觀頁已更新為定案方向（未定案仍留白）。
- 網站 repo 已取得；W0 只剩確認部署權限。

## 2. 目標架構

```text
wishcontract.dpdns.org           品牌／行銷／Devlog／Support（靜態）
api.wishcontract.dpdns.org       許願閘道／公開 Codex／支援 API（Worker）
```

- 靜態站保留現有主機（Cloudflare Pages／現有主機）；API 用獨立子網域。
- 現有 repo 已取得：沿用框架與設計，只加頁面。
- 若日後拿不到 repo：用 Astro 重建 11 頁，保留 URL 與視覺，301 舊連結（未採用，僅作 fallback）。
- 不在前端放任何 Secret；LLM key 只放 Worker。

## 3. 技術決策

| 項目 | 決定 | 備註 |
|---|---|---|
| 靜態站 | 現有框架（`WIC-Website`） | 不重做設計 |
| API | Cloudflare Worker（或同等 serverless） | 獨立子網域 |
| 快取／限流 | KV | 文字 hash → 結果 |
| 審計／支援 | D1（可選） | 30 天保留 |
| LLM | Provider-agnostic；structured output | 只用 JSON schema |
| 分析 | Cloudflare Web Analytics／Plausible | 不用 Google Analytics |
| 部署 | GitHub Action → preview → production | 可回滾 |
| 監控 | 健康檢查每 5 分鐘 | 錯誤率／成本告警 |

## 4. 頁面

| 頁面 | 狀態 | 優先 |
|---|---|---|
| `/`、`/about/`、`/games/`、`/creative/`、`/news/`、`/contact/` | 保留，微調 | P2 |
| `/games/glitch-purple/` | 改為「開發中」＋特色＋截圖＋FAQ＋Roadmap | P0 |
| `/games/glitch-purple/world/` | 加已定案 Codex；未定案留白 | P1 |
| `/games/glitch-purple/features/` | 新頁 | P0 |
| `/games/glitch-purple/roadmap/` | 新頁 | P1 |
| `/games/glitch-purple/media/` | 新頁 | P1 |
| `/games/glitch-purple/faq/` | 新頁 | P0 |
| `/games/glitch-purple/characters/` | 美術完成後 | P2 |
| `/devlog/` 或 news 標籤 | 每兩週 | P1 |
| `/press/` | Press kit | P2 |
| `/support/` | 回報／帳號／退款說明 | P0 |
| `/privacy/`、`/terms/` | 法律頁 | P0 |
| `/codex/` | 公開 Codex | P2 |
| `api.wishcontract.dpdns.org/v1/*` | API | P0（W2） |

## 5. 遊戲頁骨架

1. Hero：Glitch Purple、標語、Play on Roblox（上線後）。
2. 一句話定位＋三支柱。
3. 特色卡：許願契約、三線戰鬥、學院生活、Codex、多人。
4. 媒體：3 截圖＋30 秒預告（上線前）。
5. 世界觀：連 `/world/`，只放 canon。
6. Roadmap：M0–M10 公開版（不給承諾日期）。
7. FAQ：免費？平台？語言？付費隨機？進度？
8. 追蹤：Roblox 體驗頁、Devlog。

## 6. 部署與環境

| 環境 | 用途 | 資料 |
|---|---|---|
| Preview | PR 預覽 | 無真實 API |
| Production | 正式 | Worker + KV + D1 |

- Secrets：`WISH_GATEWAY_TOKEN`、`LLM_API_KEY`、`SUPPORT_WEBHOOK`（可選）。
- 部署前：`openapi.yaml` lint、連結檢查、Lighthouse。
- 部署後：smoke test `/v1/health`、首頁、遊戲頁、Support。
- 回滾：保留上一個 deployment；DNS 不變。

## 7. W0–W4

| 階段 | 工作 | 完成 |
|---|---|---|
| W0 | 取得 repo（已完成）；確認部署權限；稽核框架、主機、DNS | 可改站 |
| W1 | 遊戲頁、FAQ、Support、Privacy、Terms | 可對外說明 |
| W2 | Worker、Secrets、限流、快取、健康檢查 | 遊戲可呼叫 |
| W3 | 公開 Codex、Devlog 流程、Press Kit | 內容自動化 |
| W4 | OAuth／帳號頁（可選） | 玩家功能 |

## 8. 驗收

- [ ] 現有 11 頁保留、無 404；新頁可導航。
- [ ] 遊戲頁可清楚說明「這是什麼、怎麼玩、什麼時候有」。
- [ ] `/v1/health` 200；`/v1/wish/interpret` 認證／限流／fallback 正確。
- [ ] 公開 Codex 與遊戲一致。
- [ ] 隱私／條款／Support 上線。
- [ ] 手機 Lighthouse ≥90；LCP <2.5s。
- [ ] 遊戲內沒有網站 URL。

## 9. 待確認

- [x] 網站原始碼是否可取得？已取得：<https://github.com/Tianci-Sky/WIC-Website>。
- [ ] 主機是 Cloudflare 還是其他？
- [ ] 是否做 `/codex/` 公開頁？
- [ ] 是否做 OAuth 連結？
- [ ] 是否要英文版？
