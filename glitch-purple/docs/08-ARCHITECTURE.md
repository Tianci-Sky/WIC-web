# 08 — 技術架構：服務、控制器、遠端與資料流

> 狀態：Phase 0 定案；Phase 1 實作｜擁有者：Sky｜最後更新：2026-11-28

## 1. 目標

- 讓 45+ 個服務／控制器有**清楚邊界**：誰擁有資料、誰能改、誰只讀。
- 啟動順序可預測；任何服務失敗不會拖垮整個遊戲。
- 遠端事件集中管理，預設安全；新增功能不用重造輪子。
- 客戶端只做輸入、預測、顯示；伺服器做所有權威判斷。
- 可測試：純邏輯抽成模組，不依賴 Roblox 全域。

## 2. 分層

| 層 | 位置 | 內容 | 規則 |
|---|---|---|---|
| ReplicatedFirst | `src/replicatedfirst` | 載入畫面、最小啟動 | 不能 require `Shared` 以外的東西 |
| Shared | `ReplicatedStorage.Shared` | 定義、型別、工具、Net schema、常數 | 不含 Secret、不含伺服器邏輯 |
| Server | `ServerScriptService.Server` | Bootstrap、Services、Security | 唯一能寫 DataStore／發獎／算傷害 |
| Client | `StarterPlayerScripts.Client` | Bootstrap、Controllers、UI | 只做輸入、預測、顯示 |
| Remotes | `ReplicatedStorage.Remotes` | 執行時建立 | 由 `Net` 統一管理，不手動塞 |

## 3. 啟動生命週期

```text
Server:
  ServerBootstrap
    → Core.Init()          -- Config、Logger、Flags
    → Net.Init()           -- 建立 Remotes
    → Data.Init()          -- DataStore、ProfileStore
    → 其他 Services.Init() -- 只初始化，不 yield
    → 所有 Services.Start()-- 連事件、啟動迴圈
    → ServerReady = true

Client:
  ClientBootstrap
    → 等待 ServerReady（Attribute）
    → Shared 載入完成
    → Controllers.Init()
    → Controllers.Start()
    → UI 建立
    → 等待 ProfileLoaded
```

- 服務順序由 `ServiceOrder` 明確定義；不要靠 `require` 順序。
- `Init` 不能 yield；需要非同步的放 `Start`（用 `task.spawn`）。
- 任何服務 `Init` 失敗 → 記錄、標記 disabled、繼續啟動（除非是 Core／Data）。
- 客戶端在 `ServerReady` 前顯示載入畫面，不讓玩家操作。

## 4. 服務註冊與依賴注入

```lua
-- src/server/bootstrap.server.lua（Phase 1 示意）
local ServiceRegistry = require(script.Parent.Core.ServiceRegistry)

ServiceRegistry.Register("Config", require(script.Parent.Services.ConfigService))
ServiceRegistry.Register("Data", require(script.Parent.Services.DataService))
ServiceRegistry.Register("Combat", require(script.Parent.Services.CombatService))

ServiceRegistry.Start({
    "Config", "Logger", "Net", "Data",
    "Player", "Character", "Combat", "BasicAttack", "Weapon", "Ability",
    "Wish", "Academy", "Lesson", "NPC", "World", "Economy", "Codex",
    "Progression", "Social", "Admin", "Telemetry",
})
```

- `ServiceRegistry:Get(name)` 回傳服務；不要在服務之間互相 `require`。
- 依賴在 `Init(deps)` 傳入，測試時可替換 mock。
- 服務只能透過公開方法溝通；不要直接改別人的資料。

## 5. EventBus 與 Signal

- 用 `Signal` 做本地事件；跨系統用事件名稱，不用直接呼叫。
- 事件命名：`Domain.Action`（例：`Combat.HitResolved`、`Wish.Granted`、`Lesson.Completed`）。
- 每個事件有 payload 型別；文件化在 `docs/08` 或對應服務。
- 連線用 Trove 管理；`Destroy` 時全部斷開。
- 不把事件當遠端用；跨客戶端要經過 `Net`。

## 6. Net：遠端事件層

### 6.1 定義

```lua
-- src/shared/core/Net/Remotes.lua（Phase 1 示意）
Net.Define("Combat_Attack", {
    kind = "Event",
    direction = "ClientToServer",
    rate = { count = 8, window = 1 },
    schema = {
        styleId = "string",
        comboIndex = "number",
        aim = "Vector3",
    },
})

Net.Define("Combat_HitConfirmed", {
    kind = "Event",
    direction = "ServerToClient",
})
```

### 6.2 伺服器行為

1. 啟動時在 `ReplicatedStorage.Remotes` 建立對應 Instance。
2. 客戶端用 `Net:Get("Combat_Attack")` 取得 wrapper；不需要知道 Instance 路徑。
3. `OnServerEvent` 先做：
   - 玩家存在、未封禁、未載入中。
   - payload 型別／長度／NaN 檢查。
   - rate limit（token bucket，按玩家＋remote）。
   - 狀態機（存活、非硬直、非載入）。
   - 業務驗證（距離、所有權、冷卻、能量）。
4. 失敗：回傳錯誤碼（可選）＋記 log；不洩漏內部細節。
5. 成功：呼叫服務方法；回傳結果用另一個 remote 或 `RemoteFunction`（少用）。

### 6.3 錯誤碼

| 碼 | 意思 | 客戶端處理 |
|---|---|---|
| `OK` | 成功 | 播放 |
| `RATE_LIMITED` | 太頻繁 | 忽略，不提示 |
| `INVALID_STATE` | 死亡／硬直／載入中 | 忽略 |
| `NOT_UNLOCKED` | 未解鎖 | 提示 |
| `OUT_OF_RANGE` | 距離不對 | 忽略或提示 |
| `NO_RESOURCE` | 能量／材料不足 | 提示 |
| `COOLDOWN` | 冷卻中 | 顯示剩餘 |
| `SERVER_ERROR` | 內部錯 | 通用錯誤 |

## 7. Config 與 Feature Flags

```lua
Config = {
    Version = "0.1.0",
    Environment = "production", -- production / staging / dev
    Features = {
        WishGateway = true,
        PvP = false,
        PaidRandom = false,
        CodexPublicSync = true,
    },
    Limits = {
        MaxPlayers = 20,
        WishCooldown = 86400,
        AttackRate = 8,
    },
}
```

- Feature flag 由伺服器讀；需要即時切換的用 `ReplicatedStorage` Attribute 或 `RuntimeConfig`（DataStore）。
- 客戶端不能改 flag；只讀。
- 發布時把 `Environment` 與 `Version` 寫進 log，方便追蹤。

## 8. 錯誤處理與日誌

- `Logger.info/warn/error(scope, message, data)`；`data` 不含 PII。
- 每個遠端 handler 用 `xpcall` 包住，記錄 traceback；不要讓單一請求 crash 服務。
- 已知錯誤（冷卻、距離）用 `warn` 或 debug；未知錯誤用 `error`。
- 錯誤上報取樣：同一錯誤每 60 秒最多 1 次，避免洗版。
- 客戶端錯誤（UI）用 `Logger` 回傳；不要在正式版顯示 traceback。

## 9. 資料流示例

### 9.1 攻擊

```text
Client Input → BasicAttackController（預測動畫）
  → Net Combat_Attack → Server 驗證
  → BasicAttackService 取 style/combo
  → CombatService 算 hitbox/damage
  → 套用 HP/狀態 → Net Combat_HitConfirmed
  → Client 顯示傷害／VFX；Server 寫入遙測
```

### 9.2 許願

```text
Client WishUI → Net Wish_Submit
  → WishService：過濾、冷卻、本地匹配
  → 不足 → GatewayClient（HttpService + Secret）→ 驗證
  → 契約預覽（Server → Client）
  → Client 確認 → Net Wish_Confirm
  → 發放 AbilityInstance → DataService 存檔 → Net Wish_Granted
```

### 9.3 存檔

```text
PlayerAdded → DataService 載入（會話鎖）→ ProfileLoaded
  → 各服務讀取 → 遊玩
  → 每 60s / 重要事件 → Profile:Save()
  → PlayerRemoving → Save + Release
```

## 10. 資料夾與模組

```text
src/
├─ replicatedfirst/
│  └─ LoadingScreen.client.lua
├─ shared/
│  ├─ core/            -- Config, Constants, Net, Signal, Trove, Logger, Types, Util
│  ├─ definitions/     -- AttackStyles, Weapons, Abilities, Skills, Courses, Books, NPCs, Enemies, Audio
│  ├─ types/           -- Profile, Combat, Wish, UI
│  └─ util/            -- Math, Table, Time, Validation
├─ server/
│  ├─ bootstrap.server.lua
│  ├─ core/            -- ServiceRegistry, Bootstrap
│  ├─ services/        -- 45+ services
│  └─ security/        -- RemoteValidator, RateLimiter, AntiExploit, PurchaseValidator
└─ client/
   ├─ bootstrap.client.lua
   ├─ controllers/     -- Input, Camera, Combat, Ability, UI, Audio, VFX
   └─ ui/              -- screens, components, theme
```

## 11. 可測試性

- 純邏輯（傷害、匹配、遷移、經濟）不 require Roblox 服務；用注入的 `rng`、`clock`。
- 每個服務有 `New(deps)` 或 mock 介面；測試不啟動整個遊戲。
- 整合測試用 Studio 測試 place；不依賴正式資料。
- CI 只跑純邏輯與 build；Roblox 執行期測試手動／Windows job。

## 12. 驗收（Phase 1）

- [ ] 伺服器啟動順序正確；單一服務失敗不拖垮全部。
- [ ] `Net` 自動建立 Remotes；客戶端可取得。
- [ ] 所有 handler 有型別、rate limit、狀態檢查。
- [ ] 攻擊／許願／存檔三條資料流可跑通（可用假資料）。
- [ ] 日誌有 scope、版本、環境；不含 PII。
- [ ] Feature flag 可切換且不影響客戶端。

## 13. 待確認

- [ ] 是否使用 ProfileStore 或自寫 Profile 管理？（目前 ProfileStore）
- [ ] 是否引入 DI 容器，或只用 Registry？（目前 Registry）
- [ ] 是否用 `Actor` 平行處理大量 AI？（Phase 7 再評估）
- [ ] 是否要把 UI 做成 component 框架（Fusion）或原生？（目前原生＋輕量 component）
- [ ] 是否要支援主機版（影響輸入與 UI）。
