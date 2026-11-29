# 10 — 安全、防作弊與驗證矩陣

> 狀態：Phase 0 定案｜擁有者：Sky｜最後更新：2026-11-28

## 1. 信任邊界

```text
[客戶端] --不可信--> [遠端事件] --驗證--> [伺服器服務] --唯一寫入--> [DataStore / 經濟]
     |                                      |
     | 只做輸入、預測、顯示                  | 傷害、獎勵、價格、解鎖、存檔
     v                                      v
  外掛可以改這裡                        這裡不能被客戶端改
```

**原則**：客戶端傳來的任何東西都可能是假的；只接受「輸入意圖」與「有限參數」，其餘由伺服器重算。

## 2. 威脅模型

| 威脅 | 例子 | 影響 | 對策 |
|---|---|---|---|
| 傷害竄改 | 客戶端送 9999 傷害 | 經濟／PvP 崩壞 | 伺服器算傷害；只收輸入 |
| 速度／傳送 | 加速、飛、穿牆 | 不公平、卡地形 | 伺服器位置檢查、容差、回報 |
| 遠端洗頻 | 每秒送 1000 次攻擊 | 伺服器卡頓 | token bucket、斷線／靜默 |
| 技能濫用 | 未解鎖技能、無能量 | 進度破壞 | 檢查解鎖、能量、冷卻 |
| 物品複製 | 同時開兩個交易／存檔 | 經濟崩壞 | 單一寫入、會話鎖、交易關閉 |
| 購買重放 | 重複 `ProcessReceipt` | 重複發獎 | `PurchaseId` 冪等、`processedReceipts` |
| 許願濫用 | 洗 API、注入 prompt | 成本／內容風險 | 過濾、限流、schema、白名單 |
| 管理員濫權 | 假管理員指令 | 資料被改 | 群組等級＋白名單＋審計 |
| 金鑰外洩 | API key 寫進程式 | 外部服務被盜用 | Secrets Store、只在伺服器 |
| 文字不當 | 玩家輸入髒話／PII | 平台處分 | `TextService` 過濾、PII 偵測 |
| 交易詐騙 | 線下交易 | 玩家損失 | 首發無交易；未來用官方系統 |

## 3. 遠端驗證矩陣

| Remote | 方向 | 驗證 | 頻率 | 失敗處理 |
|---|---|---|---|---|
| `Combat_Attack` | C→S | 存活、非硬直、style 已解鎖、combo 合法、距離、LOS、冷卻 | 8/s | 靜默拒絕＋log |
| `Combat_Block` | C→S | 存活、Stamina、方向 | 4/s | 靜默 |
| `Combat_Dodge` | C→S | 存活、Stamina、冷卻、方向 | 4/s | 靜默 |
| `Ability_Cast` | C→S | 技能已解鎖、能量、冷卻、硬直、距離 | 2/s | 錯誤碼 |
| `Ability_SetLoadout` | C→S | 擁有技能、4 格、非戰鬥 | 1/s | 錯誤碼 |
| `Weapon_Equip` | C→S | 擁有、相容、非戰鬥 | 2/s | 錯誤碼 |
| `Style_Set` | C→S | 已解鎖、非戰鬥 | 1/s | 錯誤碼 |
| `Wish_Submit` | C→S | 長度、過濾、冷卻、非載入 | 1/30s + 1/24h | 提示 |
| `Wish_Confirm` | C→S | 有 pending contract、未過期 | 1/5s | 提示 |
| `Lesson_Action` | C→S | 課程存在、step 合法、目標、距離 | 4/s | 靜默／提示 |
| `NPC_Interact` | C→S | NPC 存在、距離 ≤15、冷卻 | 4/s | 靜默 |
| `Shop_Buy` | C→S | 商品存在、伺服器價格、錢包、庫存 | 2/s | 錯誤碼 |
| `Codex_Read` | C→S | 已解鎖、bookId 存在 | 4/s | 靜默 |
| `Party_Invite` | C→S | 目標在線、非自己、非黑名單、冷卻 | 1/5s | 提示 |
| `UI_Ready` | C→S | 只一次 | 1/s | 忽略 |
| `Admin_Command` | C→S | 群組等級、白名單、指令白名單 | 1/s | 拒絕＋審計 |
| `Telemetry_Batch` | C→S | schema、大小、取樣 | 1/10s | 丟棄 |
| `Wish_Granted` | S→C | 只給該玩家 | — | — |
| `Combat_HitConfirmed` | S→C | 只給相關玩家 | — | — |

## 4. 速率限制

- 用 token bucket：每位玩家、每個 remote 獨立；超限靜默丟棄，連續超限 10 秒 → 記錄／暫時踢出。
- 全域上限：每位玩家 40 remote/s；每個伺服器 2,000 remote/s（20 人）。
- HTTP：每個遊戲伺服器 500 requests/min（Roblox 限制）；許願閘道自己再限 30/min/universe。
- DataStore：不要每幀寫；見 `07-DATA-PERSISTENCE.md`。

## 5. 戰鬥防作弊

- 伺服器用角色位置＋100ms 歷史建立 hitbox；不接受客戶端目標清單。
- 距離容差：PvE +2 studs、PvP +1.5；超過拒絕。
- LOS 射線：從攻擊者頭部到目標中心；被牆擋就拒絕。
- 垂直容差 ±4 studs；防止打不同樓層。
- 同一攻擊對同一目標只結算一次；AoE 最多 8 個目標。
- 速度檢查：水平速度 > 60 studs/s（衝刺 24）且持續 2 秒 → 回拉＋記錄；傳送 >100 studs → 檢查是否合法傳送。
- 不信任 `Humanoid.Health` 的客戶端變化；用伺服器屬性。
- 動畫只影響顯示；命中窗口由伺服器時間決定。

## 6. 經濟與購買

- 錢包、價格、庫存、獎勵由伺服器持有；客戶端只顯示。
- `MarketplaceService.ProcessReceipt`：
  1. 檢查 `PurchaseId` 是否已處理（Profile `processedReceipts`）。
  2. 驗證產品 ID、玩家、數量。
  3. 發獎並存檔；成功才回傳 `PurchaseGranted`。
  4. 失敗回傳 `NotProcessedYet`，不要吞掉。
- Game Pass 用 `UserOwnsGamePassAsync` 檢查；不要只信客戶端。
- 退款／chargeback：照 Roblox 流程；不手動補償數值。
- 交易系統首發關閉；未來要開時先做 dup 防護與審計。

## 7. 資料安全

- 只有 `DataService` 能寫 Profile；其他服務呼叫它的方法。
- 會話鎖：同帳號同時只能一個伺服器寫。
- 載入驗證 schema；拒絕未知／超範圍值。
- 遷移前備份；失敗回滾。
- 不把 Profile 複製到 `ReplicatedStorage`；只給客戶端需要的摘要。
- 不在日誌寫原文、email、IP、Token。

## 8. 管理員

- 權限：Roblox Group 等級 ≥ 250（或自訂白名單）；雙人確認高風險指令。
- 指令白名單：`/give`、`/tp`、`/spawn`、`/setlevel`、`/save`、`/backup`、`/kick`、`/ban`、`/reload`。
- 每個指令寫審計：時間、管理員 UserId、目標、參數、結果。
- 不提供「改傷害」「改掉落率」的即時指令；要改就改 Config 並重啟。
- 管理員 UI 不在客戶端暴露按鈕；用聊天指令或除錯工具。

## 9. Secrets 與外部 API

- 用 Creator Dashboard → Secrets 存放 `WISH_GATEWAY_TOKEN`；`HttpService:GetSecret("WISH_GATEWAY_TOKEN")`。
- Secrets 只在正式伺服器／協作測試可用；本機測試用 Local Secrets。
- Secret 只能放 URL 或 header，不能放 body。
- 不在 `ReplicatedStorage`、`StarterGui`、`Workspace`、`ServerStorage` 的公開地點放明文。
- 定期輪替（每季或懷疑外洩時）；舊 token 立即撤銷。
- 只允許 `https://api.wishcontract.dpdns.org` 域名（Secret 設定 domain 限制）。

## 10. 許願閘道安全

- Bearer token＋timestamp＋nonce；60 秒重放窗口；body ≤4KB。
- 只接受 JSON schema；未知欄位拒絕。
- 只回傳白名單標籤與 ID；不執行模型輸出。
- 不送 UserId；用 hash 限流。
- 超時 3 秒；失敗 fallback；不把錯誤細節給客戶端。
- 成本上限與斷路器；異常流量告警。
- 日誌 30 天；不含原文。

## 11. 文字與社群

- 所有玩家輸入（許願、聊天、名稱）用 `TextService:FilterStringAsync`；顯示用 `GetNonChatStringForUserAsync` 或 `BroadcastAsync`。
- 使用 `TextChatService` 的預設聊天；不要自建未過濾聊天。
- 檢舉流程：遊戲內檢舉 → 記錄 → 管理員處理 → 必要時停權。
- 禁止在遊戲內顯示站外 URL；官網連結只放體驗詳情頁的 Social Links（16+ 年齡驗證可見）。

## 12. 日誌、審計與事故

- Log 等級：DEBUG／INFO／WARN／ERROR；正式環境只開 INFO 以上。
- 安全事件：`security.rate_limit`、`security.invalid_payload`、`security.speed`、`security.purchase_replay`、`security.admin_action`。
- 事故處理：偵測 → 限制功能（feature flag）→ 修復 → 公告 → 回溯。
- 每季做一次外掛情境演練（改速度、改傷害、洗頻、重放購買）。

## 13. 測試清單

- [ ] 客戶端改傷害／送假目標 → 伺服器拒绝。
- [ ] 每秒 100 次攻擊 → 被限流，不卡伺服器。
- [ ] 未解鎖技能／無能量 → 拒絕。
- [ ] 同帳號兩伺服器 → 會話鎖生效。
- [ ] 重複 `ProcessReceipt` → 只發一次。
- [ ] 許願含 URL／電話／email → 拒絕。
- [ ] 假管理員指令 → 拒絕＋審計。
- [ ] Secret 不在客戶端可見。
- [ ] 文字過濾生效。

## 14. 驗收（Phase 1–3）

- [ ] 遠端矩陣全部實作。
- [ ] 限流與日誌可觀測。
- [ ] 戰鬥／購買／存檔無客戶端權威。
- [ ] Secrets 設定與輪替流程文件化。
- [ ] 事故演練一次。

## 15. 待確認

- [ ] 是否要把管理員指令做成 UI（目前聊天指令）。
- [ ] 是否開交易（目前不；若開，需 dup 防護）。
- [ ] 是否要引入第三方 anti-cheat（目前自寫，Roblox 不允許外部程式）。
- [ ] 停權是永久或可上訴（目前可上訴，30 天）。
- [ ] 檢舉資料保留多久（目前 90 天）。
