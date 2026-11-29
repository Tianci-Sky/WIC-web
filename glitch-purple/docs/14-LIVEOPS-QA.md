# 14 — 營運、遙測與 QA

> 狀態：Phase 0 定案｜擁有者：Sky＋共同｜最後更新：2026-11-28

## 1. 營運原則

1. **先量測再改**：沒有數據不改平衡。
2. **小步發布**：每兩週一個 patch；每月一個內容更新。
3. **可回滾**：每個版本保留上一個 place 版本與 build。
4. **玩家看得到**：Devlog／更新公告／已知問題。
5. **安全優先**：資料、付費、外掛問題先於新內容。

## 2. 遙測事件

| 事件 | 時機 | 主要欄位 |
|---|---|---|
| `session.start` | 加入 | 版本、裝置、語言、是否新玩家 |
| `tutorial.step` | 新手每一步 | step、耗時、是否跳過 |
| `combat.attack` | 普攻命中／落空 | 模式、目標類型、傷害 |
| `combat.skill_cast` | 技能施放 | 異能、技能、命中、能量 |
| `combat.death` | 死亡 | 地點、敵人、等級 |
| `boss.attempt` | 進 Boss 區 | 隊伍人數、階段 |
| `boss.result` | 擊敗／失敗 | 時長、階段、獎勵 |
| `lesson.start` | 開始課程 | 課程、等級 |
| `lesson.complete` | 完成 | 課程、分數、耗時、是否重試 |
| `wish.open` | 開許願 | 是否首次 |
| `wish.submit` | 送出 | 長度、locale、是否含錯誤 |
| `wish.result` | 取得 | 異能、來源（local／gateway／choice）、是否重複 |
| `economy.earn` | 獲得貨幣 | 來源、數量、貨幣 |
| `economy.spend` | 消耗 | 來源、數量、貨幣 |
| `shop.purchase` | 購買 | 商品、價格、貨幣 |
| `codex.read` | 閱讀 | 書、進度 |
| `ui.error` | 客戶端錯誤 | 畫面、錯誤碼 |
| `perf.client` | 每 60 秒 | FPS、記憶體、裝置 |
| `perf.server` | 每 60 秒 | heartbeat、玩家數、remote 數 |
| `security.flag` | 可疑行為 | 類型、玩家 hash、伺服器 |

- 不在事件中放玩家原文、email、IP、UserId 明文；用內部 ID／hash。
- 取樣：高頻事件（attack）10%；低頻事件（purchase、wish）100%。
- 批次送出：每 10 秒或 20 個事件；失敗丟棄（不影響遊戲）。

## 3. 儀表板

| 儀表板 | 指標 |
|---|---|
| 留存 | D1／D7／D30、新玩家、回流 |
| 新手 | 10 分鐘完成率、卡點、跳過率 |
| 戰鬥 | 各模式使用率、命中率、死亡、Boss 通關 |
| 學院 | 課程完成率、重試、考試分數 |
| 許願 | 本地／閘道比例、失敗、成本、p95 |
| 經濟 | 產出／消耗、貨幣中位數、付費轉化 |
| 效能 | FPS、記憶體、server heartbeat、錯誤率 |
| 安全 | 限流、無效 payload、購買重放、停權 |

- 工具：Creator Hub 內建分析為主；自建遙測用 Worker + D1／試算表。
- 每週一看上週數據；每月一做一次平衡檢視。

## 4. 管理工具

| 指令 | 權限 | 用途 |
|---|---|---|
| `/give <player> <currency> <n>` | Admin | 客服補償（需記錄） |
| `/tp <player> <zone>` | Admin | 處理卡點 |
| `/spawn <bossId>` | Admin | 測試 |
| `/setlevel <player> <n>` | Admin | 測試 |
| `/save <player>` | Admin | 強制存檔 |
| `/backup <player>` | Admin | 快照 |
| `/kick <player> <reason>` | Mod | 違規 |
| `/ban <player> <days> <reason>` | Admin | 停權 |
| `/reload <config>` | Admin | 切換 feature flag |
| `/announce <text>` | Admin | 全服公告（過濾） |

- 所有指令寫審計：時間、管理員、目標、參數、結果。
- 高風險（give、ban）需雙人確認或事後 review。
- 管理員不在客戶端 UI 暴露；用聊天指令＋權限檢查。

## 5. 發布流程

```text
PR → CI（lint／type／data／build）
  → Dev place 測試
  → Staging place（獨立 DataStore）測試
  → 版本標記（0.1.0）
  → Production 發布（離峰時段）
  → 監控 30 分鐘（錯誤率、FPS、留存）
  → 公告／Devlog
```

- 版本號：`MAJOR.MINOR.PATCH`；寫進 `Config.Version` 與 log。
- 資料遷移：先 Staging 用 fixture 測試；Production 前備份。
- 回滾：保留上一個 place 版本；若資料已遷移，回滾程式要能讀新資料（向後相容至少 2 版）。
- 發布窗口：避免週五晚上與活動前；急修除外。
- 變更公告：官網 news／Devlog；遊戲內用通知（不顯示 URL）。

## 6. 事故處理

| 等級 | 例子 | 回應 |
|---|---|---|
| S1 | 資料遺失、付費錯誤、無法登入 | 立即回滾／停功能；2 小時內公告 |
| S2 | 戰鬥外掛、經濟漏洞 | 24 小時內修；停相關功能 |
| S3 | 個別卡點、UI 錯誤 | 下次 patch |
| S4 | 外觀、文字 | 排入 backlog |

流程：偵測 → 影響範圍 → 停功能（feature flag）→ 修復 → 驗證 → 公告 → 事後檢討。
- 保留事故記錄：時間、原因、影響、處理、預防。

## 7. QA 策略

### 7.1 測試層級
| 層級 | 工具 | 範圍 |
|---|---|---|
| 單元 | Jest-Lua／Lune | 傷害、匹配、遷移、經濟、評分 |
| 整合 | Studio 測試 place | 啟動、存檔、戰鬥、課程、許願、購買 |
| E2E | 手動 | 新手流程、Boss、商店、手機 |
| 壓測 | 多客戶端／機器人 | 20 人、10 分鐘 |
| 安全 | 自寫 fuzz 腳本 | 遠端、速度、傷害、購買 |
| 相容 | 實機 | Windows、Android 低／中、iOS、平板、Console |

### 7.2 裝置矩陣
| 裝置 | 優先 | 目標 |
|---|---|---|
| Windows PC（中階） | P0 | 60 FPS |
| Android 中階（4GB RAM） | P0 | 30 FPS |
| Android 低階（3GB） | P1 | 30 FPS、不崩 |
| iPhone 12+ | P1 | 60 FPS |
| iPad | P2 | 30 FPS |
| Xbox／PlayStation | P2 | 30 FPS |

### 7.3 效能閘門
- 加入 <15 秒；PC 60 FPS、手機 30 FPS。
- 可見 parts ≤8k、tris ≤250k、記憶體 ≤1.2GB（手機）。
- Server heartbeat p95 <12ms（20 人）。
- 每位玩家 remote <20/s、下行 <50KB/s。

### 7.4 安全測試
- 改傷害、改速度、傳送、洗頻、重複命中、未解鎖技能、無能量、重放購買、假管理員、許願注入。
- 每次 patch 跑一次關鍵案例。

### 7.5 在地化／無障礙
- 切換 zh-Hant／en；長字串不破版。
- 文字放大 150%；色盲模式；減少動態。
- 手機安全區域（瀏海、手勢）。

## 8. Bug 嚴重度

| 等級 | 定義 | 處理 |
|---|---|---|
| P0 | 無法遊玩、資料遺失、付費錯誤 | 立即修 |
| P1 | 主要功能壞、嚴重外掛 | 24 小時 |
| P2 | 次要功能、平衡 | 下次 patch |
| P3 | 外觀、文字 | 排入 backlog |

## 9. 試玩節奏

| 階段 | 對象 | 頻率 | 目的 |
|---|---|---|---|
| 內部 | 兩人 | 每週五 | 手感、進度 |
| Alpha | 20 人 | 每月 | 新手、留存、Bug |
| Beta | 100 人 | 上線前 1 個月 | 效能、經濟、安全 |
| 上線 | 公開 | — | 監控 |

每次試玩：3 個問題、1 個觀察、1 個修正；不要只看「好不好玩」。

## 10. 上線檢查表（摘要）

- [ ] 資料：遷移、備份、刪除流程演練。
- [ ] 付費：Game Pass／Dev Product 收據冪等；PolicyService。
- [ ] 安全：遠端矩陣、限流、Secret、管理員審計。
- [ ] 效能：手機 30 FPS、PC 60 FPS、加入 <15s。
- [ ] 內容：6 課程、3 異能、Boss、20 Codex。
- [ ] 隱私／條款／Support 頁上線（網站，不是遊戲內連結）。
- [ ] 文字：繁中／英文；無未翻譯 key。
- [ ] 合規：年齡分級、隱私、條款、無站外連結。
- [ ] 分析：事件、儀表板、告警。
- [ ] 客服：Support 頁、回報流程、停權流程。
- [ ] 行銷：圖示、縮圖、預告、Devlog、Press Kit。
- [ ] 回滾：上一個版本可發布；資料向後相容。

## 11. 上線後節奏

- 每兩週：patch（bug、平衡）。
- 每月：內容（外觀、Codex、活動）。
- 每季：新異能／武器／區域。
- 每半年：大型更新（王都、城堡）。
- 每週：看數據、回覆社群、整理 bug。

## 12. 待確認

- [ ] 是否要做自建遙測後端（Worker + D1）或先用 Creator Hub？
- [ ] 是否要做 A/B 測試（圖示、縮圖、新手長度）？
- [ ] 客服由誰回覆（Sky 兼？）。
- [ ] 停權申訴流程。
- [ ] 是否要開 Discord／社群（需 13+ 規範與管理人力）。
