# 內容同步：遊戲 Codex ↔ 網站

> 狀態：Phase 0 規格｜擁有者：Sky＋Season｜最後更新：2026-11-28

## 1. 單一真相

```text
src/shared/definitions/Codex.lua   （遊戲執行期資料）
design/lore/*.md                   （Season 的 canon 草案）
design/balance/codex.csv           （review 表；canon/public 欄位）
        ↓ tools/export_public_codex.py（Phase 5）
data/public/codex.json             （網站建置用）
        ↓ GitHub Action
網站 /codex/ 頁面 + API /v1/public/codex
```

- 只有 `canon = canon` **且** `public = yes` 的條目會輸出。
- 目前所有條目都是 `draft`，所以公開 Codex 應為空；這是刻意的——網站已說世界觀未定案。
- 遊戲內顯示 `draft` 內容時要標「設定整理中」；網站不得顯示。

## 2. 輸出格式

```json
{
  "version": 1,
  "generatedAt": "2026-11-28T00:00:00Z",
  "entries": [
    {
      "id": "codex.magic.basics",
      "category": "magic",
      "title": { "zh-Hant": "魔法基礎", "en": "Magic Basics" },
      "body": { "zh-Hant": "……", "en": "……" },
      "updatedAt": "2026-11-28"
    }
  ]
}
```

- `version` 用於快取失效；每次輸出遞增。
- 不含未公開欄位、解鎖條件、內部註記。
- `body` 純文字／Markdown subset；不允許 HTML／script。
- 圖片路徑只允許 `/assets/codex/…`。

## 3. 管線

1. Season 在 `design/lore/` 寫 draft，標 `canon` 後同步到 `codex.csv`。
2. Sky 執行 `python tools/export_public_codex.py`（Phase 5）。
3. 檢查輸出：只有 canon+public、schema 正確、沒有洩漏。
4. Commit `data/public/codex.json`；GitHub Action 觸發網站 build。
5. 網站部署；`/v1/public/codex` 回傳同一份 JSON（快取 1 小時）。
6. 遊戲內 Codex 仍讀 `Codex.lua`；網站讀 JSON；兩者同源。

## 4. 驗證

- [ ] 每條有 `id`、`category`、`title.zh-Hant`、`body.zh-Hant`。
- [ ] `canon=draft` 的條目不在輸出。
- [ ] `public=no` 的條目不在輸出。
- [ ] 沒有 HTML／script／外部連結。
- [ ] 圖片路徑存在。
- [ ] JSON 可被網站 build 解析。
- [ ] 版本號遞增。

## 5. 網站 API

`GET /v1/public/codex` 回傳上面的 JSON；`Cache-Control: public, max-age=3600`。
- 不需要認證。
- 不做搜尋後端；前端用 JSON 搜尋。
- 條目多於 200 時再考慮分頁。

## 6. 隱私與版權

- 只公開已定案、已審核的世界觀；不公開玩家資料、許願紀錄、內部設計。
- 圖片／文字版權歸 Wish Contract；網站 footer 標示。
- 若未來有英文版，`en` 缺翻譯時 fallback 到 `zh-Hant`，不要顯示空白。

## 7. 待確認

- [ ] 是否要把 Codex 放到 `/codex/` 或 `/games/glitch-purple/codex/`？
- [ ] 是否需要全文搜尋（JSON 前端 vs 後端）？
- [ ] 是否要讓玩家在網站看自己的解鎖進度（需 OAuth）？
- [ ] 是否要公開未定案草案（目前不）。
