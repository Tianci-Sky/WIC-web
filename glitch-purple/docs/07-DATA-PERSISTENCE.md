# 07 — 資料結構、存檔與遷移

> 狀態：Phase 0 schema 定案；Phase 1 實作｜擁有者：Sky｜最後更新：2026-11-28

## 1. 原則

1. **伺服器唯一寫入者**：客戶端不能改 Profile；所有變更經 `DataService`。
2. **版本化**：`schemaVersion` + 有序遷移；舊資料不能讓新程式爆掉。
3. **單一 key**：每位玩家一個主 Profile；避免跨 key 交易與半寫入。
4. **可序列化**：只存 ID、數字、字串、布林、陣列、字典；不存 Instance／Function／Thread。
5. **最小化**：不存可重算的數值；不存原始許願文字；不存模型。
6. **可恢復**：會話鎖、重試、快照、失敗時不覆寫。

## 2. Store 與 Key

| Store | Key | 用途 | 備註 |
|---|---|---|---|
| `GlitchPurple_Profiles_v1` | `Player_{UserId}` | 主存檔 | 單一 key；≤50 字元 |
| `GlitchPurple_Backups_v1` | `Backup_{UserId}_{yyyyMMdd}` | 遷移前／每月快照 | 保留 90 天 |
| `GlitchPurple_Moderation_v1` | `Ban_{UserId}` | 停權／檢舉 | 不含聊天原文 |
| `GlitchPurple_Config_v1` | `RuntimeConfig` | 遠端開關（可選） | 小型 |

- DataStore 名稱、key、scope 都 ≤50 字元。
- 單一 value 上限 4,194,304 bytes；讀 25 MB/min、寫 4 MB/min（每個 key）。
- 佇列上限 30 個請求；超過會丟棄，所以**不要每幀存檔**。

## 3. PlayerProfile Schema（v1）

```lua
type WeaponInstance = {
    defId: string,
    level: number,          -- 0..10
    skinId: string?,
    acquiredAt: number,
}

type AbilityInstance = {
    defId: string,
    level: number,          -- 1..10
    masteryXp: number,
    skills: { [string]: boolean },
}

type CourseProgress = {
    completed: boolean,
    bestGrade: string?,     -- A/B/C/F
    attempts: number,
    lastAt: number?,
}

type WishRecord = {
    textHash: string,       -- 不存原文
    abilityId: string,
    at: number,
    via: "local" | "gateway" | "choice",
}

type QuestState = {
    status: "active" | "complete" | "claimed",
    progress: number,
    updatedAt: number,
}

type PlayerProfile = {
    schemaVersion: number,  -- 1
    meta: {
        firstJoin: number,
        lastJoin: number,
        playTime: number,   -- 秒
        tutorialStep: number,
        lastServerId: string,
    },
    character: {
        appearance: { [string]: any },  -- 只存 Roblox 可序列化欄位
        title: string,
    },
    combat: {
        learnedStyles: { [string]: { masteryXp: number, rank: string } },
        equippedStyle: string,
        stats: { kills: number, deaths: number, bossKills: number },
    },
    weapons: {
        owned: { [string]: WeaponInstance },  -- key = instanceId
        equipped: string?,
    },
    abilities: {
        owned: { [string]: AbilityInstance }, -- key = abilityId
        active: string?,
        loadout: { string? },                 -- 4 格
        wishHistory: { WishRecord },          -- 最多 20
        rerollTokens: number,
    },
    academy: {
        courses: { [string]: CourseProgress },
        attendance: { streak: number, lastDate: string? },
        credits: number,
        gpa: number,
    },
    inventory: {
        items: { [string]: number },          -- itemId -> count
        capacity: number,
    },
    wallet: {
        gold: number,
        shards: number,
        prism: number,
    },
    codex: {
        read: { [string]: number },           -- bookId -> 0..100
        unlocked: { [string]: boolean },
    },
    world: {
        visited: { [string]: boolean },
        discoveries: { [string]: boolean },
        spawn: string,
    },
    progression: {
        level: number,
        xp: number,
        quests: { [string]: QuestState },
        achievements: { [string]: boolean },
        daily: {
            date: string,
            loginDay: number,
            quests: { [string]: QuestState },
        },
    },
    settings: {
        audio: { master: number, music: number, sfx: number, ui: number },
        graphics: { quality: string, screenShake: boolean },
        controls: { [string]: string },
        language: string,
        privacy: { allowTelemetry: boolean },
    },
    audit: {
        lastSave: number,
        sessionId: string,
        version: number,
    },
    processedReceipts: { string },            -- 最多 50，防重複發獎
}
```

### 3.1 欄位規則

- `weapons.owned` 的 key 是 `instanceId`（UUID），不是 `defId`；同一把武器可有多個實例。
- `abilities.owned` 的 key 是 `abilityId`；一個異能只能有一個實例，重複轉碎片。
- `codex.read` 的 value 是 0–100；`unlocked` 才是是否看得到。
- `wishHistory` 不存原文，只存 hash；避免隱私與容量問題。
- `processedReceipts` 只保留最近 50 個 PurchaseId。
- `settings.controls` 只存 key 名稱，不存 Roblox 物件。

## 4. 容量預算

| 區塊 | 典型大小 | 上限 |
|---|---|---|
| 基本／設定 | 2 KB | 5 KB |
| 武器（20 把） | 4 KB | 20 KB |
| 異能（10 個） | 3 KB | 15 KB |
| Codex（200 條） | 6 KB | 20 KB |
| 任務／成就（100 個） | 10 KB | 30 KB |
| 許願歷史（20 筆） | 4 KB | 10 KB |
| 其他 | 5 KB | 20 KB |
| **合計** | **<35 KB** | **硬上限 150 KB** |

- 超過 100 KB → `Logger.warn` + 遙測；超過 150 KB → 拒絕新增非必要資料，提示玩家清理（例如許願歷史）。
- 4 MB 是 DataStore 硬上限，但我們**不要接近**；大資料代表設計有問題。

## 5. 載入流程

```text
PlayerAdded
  → DataService:Load(player)
  → ProfileStore:LoadAsync(key)  （內建會話鎖）
  → 若鎖衝突：等 5 秒重試 2 次；仍失敗 → 踢出並提示
  → 驗證 schema（型別、範圍、未知欄位）
  → 若有 schemaVersion < 當前：先備份 → 執行遷移鏈
  → Profile:AddUserId(userId)   -- GDPR 關聯
  → 發送 ProfileLoaded 給其他服務
  → 角色生成
```

- 載入期間玩家看到「正在載入存檔」，不能移動。
- 載入失敗 3 次 → 踢出（避免用預設存檔覆寫真實資料）。
- 不把預設 Profile 寫回 DataStore，除非玩家完成新手引導且成功存檔。

## 6. 儲存流程

| 時機 | 行為 |
|---|---|
| 每 60 秒 | 若 `dirty` 則存；玩家分散在不同 tick，避免同時打 DataStore |
| 重要事件後 | 購買、發獎、課程完成、許願成功、武器升級 → 立即存 |
| 玩家離開 | 存一次 → 釋放會話鎖 |
| `BindToClose` | 並行 flush 所有在線玩家；預算 25 秒；超時記錄 |
| 管理員 | `/save <player>`、`/backup <player>` |

- 儲存重試 3 次（1s／2s／4s）；失敗標記 `dirty`，下一輪再試。
- 離開時儲存失敗：不要釋放會話鎖（讓其他伺服器不能載入舊資料），記錄並通知；由下一個伺服器重試。
- 不用 `SetAsync` 覆寫；用 ProfileStore 的 session-locked 寫入，避免競態。

## 7. 遷移

```lua
-- 示意
local Migrations = {
    [1] = function(profile) return profile end, -- baseline
    [2] = function(profile) profile.settings.privacy = { allowTelemetry = true }; return profile end,
}
```

規則：
1. 每次 schema 變更 +1，寫遷移函式；純函式、不改外部狀態。
2. 遷移前 `Backup_{UserId}_{timestamp}` 快照；失敗就中止，保留舊版。
3. 遷移後再驗證一次；失敗就回滾快照。
4. 只保證「上一個版本 → 當前版本」；跳版要串鏈。
5. 在 Studio 用 fixture（10 種舊版存檔）測試，不在正式環境試。
6. 遷移日誌：版本、耗時、成功／失敗、玩家數。

## 8. 備份與還原

- **遷移前**：自動快照（`GlitchPurple_Backups_v1`）。
- **每月**：Open Cloud DataStore 匯出所有 Profile（或抽樣）；存 90 天。
- **手動**：管理員 `/backup <player>`；客服可用於爭議。
- **還原**：先停用玩家寫入 → 載入快照 → 驗證 → 寫回 → 通知玩家；全程記錄。
- 不把備份放 `ReplicatedStorage`；只有伺服器可讀。

## 9. 刪除與隱私

- 玩家可透過官網支援表單／email 要求刪除；驗證身分後 30 天內完成。
- 刪除範圍：主 Profile、許願紀錄、備份（90 天後）、遙測中的可識別資料。
- 用 `Profile:AddUserId` 讓 Roblox 的 GDPR 流程可找到資料。
- 不在日誌寫玩家原文、email、IP；只寫 UserId hash 或內部 ID。
- 官網隱私政策要說明：Roblox 平台資料、網站 API、AI 供應商、保留期限。

## 10. 失敗模式

| 情況 | 處理 | 玩家看到 |
|---|---|---|
| DataStore 讀取失敗 | 重試 3 次（backoff） | 「正在重試載入」 |
| 會話鎖衝突 | 等 5 秒 ×2 | 「你的存檔正在另一台伺服器使用」 |
| 存檔損壞／schema 錯 | 嘗試最近快照；否則客服 | 「存檔需要協助」 |
| 遷移失敗 | 回滾快照、保留舊版 | 先不讓玩家進入，避免二次寫入 |
| 存檔失敗 | 保持 dirty、重試；離開時保留鎖 | 「進度保存中」 |
| BindToClose 超時 | 記錄未存玩家名單 | 下一次登入重試 |
| 購買重複 | `processedReceipts` 擋 | 只發一次 |
| Profile 過大 | 拒絕非必要寫入、提示 | 「資料過多，請清理許願歷史」 |
| DataStore 全面故障 | 開唯讀模式（不發獎、不升級） | 「目前無法保存進度」 |

## 11. 測試

- **單元**：遷移函式（fixture 1→2→3）、容量計算、receipt 冪等、schema 驗證。
- **整合**：加入／離開、60 秒自動存、`BindToClose`、同帳號兩伺服器（會話鎖）、損壞資料。
- **壓測**：50 人同時加入／離開；DataStore 請求不超限。
- **還原演練**：從快照還原一個測試帳號，確認資料完整。
- **隱私**：刪除請求流程演練。

## 12. 驗收（Phase 1）

- [ ] 玩家可加入、載入、離開、回來，資料一致。
- [ ] 同帳號不能在兩個伺服器同時寫入。
- [ ] 遷移 1→2 成功；失敗會回滾。
- [ ] `BindToClose` 在 25 秒內 flush 20 人。
- [ ] 存檔大小 <150 KB；遙測有記錄。
- [ ] 購買重複不重複發。
- [ ] 刪除流程可執行。

## 13. 待確認

- [ ] 是否需要 `MemoryStoreService` 做跨伺服器排行榜／配對？（Phase 7）
- [ ] 是否要把許願歷史搬到獨立 key？（目前單 key，20 筆足夠）
- [ ] 備份保留 90 天還是 30 天？（目前 90）
- [ ] 是否要讓玩家在官網查看存檔摘要？（Phase W3，需 OAuth）
- [ ] 是否使用 ProfileStore 或自寫會話鎖？（目前 ProfileStore，Phase 1 驗證）
