# 網站頁面規格

> 狀態：Phase 0 草案｜擁有者：Sky＋Season｜最後更新：2026-11-28

## 1. 現有 URL（不可失效）

| URL | 標題 | 動作 |
|---|---|---|
| `/` | Wish Contract — Dreams Into Worlds | 保留 |
| `/about/` | 關於我們 | 微調（加遊戲企劃角色） |
| `/games/` | 遊戲作品 | 保留 |
| `/games/glitch-purple/` | Glitch Purple | 改版（P0） |
| `/games/glitch-purple/world/` | 世界觀與背景 | 加 canon 子集 |
| `/creative/` | 創作領域 | 保留 |
| `/news/` | 新聞更新 | 加標籤 |
| `/news/studio-foundation/` | 2026-11-25 | 保留 |
| `/news/website-created/` | 2026-11-26 | 保留 |
| `/news/brand-identity-update/` | 2026-11-28 | 保留 |
| `/contact/` | 聯絡我們 | 加支援表單 |

## 2. 新頁面

### `/games/glitch-purple/features/`（P0）
- 三線戰鬥：普攻／武器／異能，各一張卡。
- 許願契約：流程圖／3 步。
- 疼痛與止痛藥：受傷累積疼痛，滿值 3 秒僵直（不是暈倒）；未滿時吃止痛藥即時削減疼痛（每顆 25%，最多 75%），滿時吃 1 顆解僵直；讀條會被打斷且不退顆。
- 學院生活：6 課程、圖書館、食堂。
- Codex：世界知識。
- 多人：Boss、競技場（標「計畫中」）。
- 每卡一個 CTA（Play／Devlog／FAQ）。
- 不寫未定案的世界觀。

### `/games/glitch-purple/faq/`（P0）
- 免費嗎？→ 免費遊玩；外觀／便利付費；沒有付費隨機。
- 平台？→ PC／手機；Console 評估中。
- 語言？→ 繁中、英文。
- 什麼時候上線？→ 開發中；Devlog 更新；不給假日期。
- 可以交易嗎？→ 首發不開放。
- 許願是 AI 生成技能嗎？→ 不是；從預設異能匹配。

### `/games/glitch-purple/roadmap/`（P1）
- M0–M10 公開版；只寫階段與成果，不寫日期。
- 已完成／進行中／計畫中三種狀態。
- 連到 Devlog。

### `/games/glitch-purple/media/`（P1）
- 3 張截圖、1 支 30 秒預告、1 張 key art。
- 圖片 alt、尺寸、版權。

### `/games/glitch-purple/characters/`（P2）
- 角色美術完成後才開；未完成不開空頁。
- 每位角色：名字（canon）、陣營、一句話、立繪。

### `/devlog/`（P1）
- 每兩週一篇：做了什麼、學到什麼、下一步。
- 標籤：Art／Tech／Design／World。
- RSS（可選）。

### `/press/`（P2）
- Fact sheet：工作室、遊戲、平台、狀態、聯絡。
- Logo（SVG／PNG）、截圖、負責人。
- 媒體聯絡：wishcontract.team@gmail.com。

### `/support/`（P0）
- Bug 回報表單（Worker → email／D1）。
- 帳號／存檔問題。
- 退款說明（Roblox 處理）。
- 隱私／刪除請求。
- 回應時間：3 個工作日。

### `/privacy/`、`/terms/`（P0）
- 隱私：收集什麼、為什麼、保留多久、第三方（Roblox、Cloudflare、LLM）、聯絡。
- 條款：使用範圍、智慧財產、免責、終止。
- 不做法律建議；上線前找可信範本／專業意見。

### `/codex/`（P2）
- 只顯示 `canon=canon` 且 `public=yes`。
- 分類、搜尋、單篇頁。
- 與遊戲同一份資料。

## 3. 導航

- 主導航：About／Games／Creative／News／Contact。
- 遊戲頁子導航：Overview／Features／World／Roadmap／Media／FAQ。
- Footer：Privacy／Terms／Support／Press／Email。
- 手機：漢堡選單；子導航横向 scroll。

## 4. SEO

| 頁 | Title | Description |
|---|---|---|
| 遊戲頁 | Glitch Purple — 魔法學院開放世界 | 許願契約、普攻／武器戰鬥、學院生活；Wish Contract 原創企劃。 |
| Features | 遊戲特色 — Glitch Purple | 普攻／武器雙線、疼痛與止痛藥、學院課程、Codex；異能開發中。 |
| FAQ | 常見問題 — Glitch Purple | 平台、費用、語言、開發進度。 |
| Devlog | Devlog — Wish Contract | 開發紀錄。 |

- 每頁 canonical、OG image（1200×630）、`hreflang`（日後）。
- 結構化資料：`VideoGame`、`FAQPage`。
- `sitemap.xml` 每次部署更新；`robots.txt` 允許索引。

## 5. 內容所有權

| 內容 | 撰寫 | 審核 |
|---|---|---|
| 遊戲特色／FAQ／Roadmap | Sky | Season（世界觀） |
| 世界觀／Codex／角色 | Season | Sky（系統一致性） |
| 美術／截圖／預告 | Season | Sky（規格） |
| Devlog | 共同 | 共同 |
| 隱私／條款 | Sky | 專業意見（上線前） |

## 6. 待確認

- [ ] 是否保留現有 `/news/` 或改成 `/devlog/`？
- [ ] 是否開英文版？
- [ ] 是否開 `/codex/`（SEO vs 維護成本）？
- [ ] 是否要會員／OAuth？
- [ ] 是否要 newsletter（需隱私同意）？
