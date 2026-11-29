# 18 — 開發規範與 Definition of Done

> 狀態：Phase 0 定案｜擁有者：Sky｜最後更新：2026-11-28

## 1. 語言與文件

| 用途 | 語言 |
|---|---|
| 文件、企劃、世界觀 | 繁體中文（技術名詞保留英文） |
| 程式碼、變數、函式、註解 | 英文 |
| 玩家介面 | `zh-Hant` 為源語言，`en` 為第二語言 |
| 資料 ID | 英文小寫 + 點號分類，例：`style.one_hand`、`ability.water.tide` |
| Git commit | 英文（Conventional Commits） |

- 文件一律 Markdown；檔名 `NN-TOPIC.md`（例：`02-COMBAT.md`）。
- 每份文件開頭有：狀態、擁有者、最後更新。
- 未定案內容標 `[待世界觀確認]` 或 `[待決策]`；不要用模糊語氣假裝定案。
- 表格優先於長段落；數值要標單位。

## 2. Luau 程式規範

- 所有模組 `--!strict`；不允許 `--!nonstrict` 除非有註解說明。
- 使用 `task.wait`、`task.spawn`、`task.delay`；禁止 `wait`、`spawn`、`delay`。
- 禁止在正式程式使用 `print`；用 `Logger.info/warn/error`。
- 禁止 `game.Players` 之類的服務直接硬寫；用 `game:GetService` 並集中在 `Core/Services`。
- 不使用 `_G`、`shared`；跨系統用服務介面或 EventBus。
- 不明確的型別要寫 `type`；公開函式要有參數／回傳型別。
- 不使用 `pcall` 吞錯；要記錄、分類、處理。
- 不寫巨大的 `if/else` 鏈；用資料表／dispatch table。
- 不在 `RunService.RenderStepped` 做昂貴運算；用節流或累加器。
- 不在客戶端決定傷害、獎勵、掉落、價格、解鎖。
- 每個 `Connection`、`Instance`、`Thread` 都要有清理（Trove 或 `Destroy`）。
- 不使用 `Instance.new` 在迴圈中大量建立；用物件池。

### 2.1 命名

| 類型 | 規則 | 範例 |
|---|---|---|
| 服務 | `XxxService` | `CombatService` |
| 控制器 | `XxxController` | `CameraController` |
| 模組 | `PascalCase` | `DamageMath` |
| 函式／方法 | `PascalCase` | `ResolveHit` |
| 變數 | `camelCase` | `attackPower` |
| 常數 | `UPPER_SNAKE` | `MAX_TARGETS` |
| 遠端事件 | `Domain_Action` | `Combat_Attack` |
| 資料 ID | `category.snake` | `weapon.training_blade` |
| 檔案 | 與模組同名 | `CombatService.lua` |
| 資料夾 | `lowercase` | `services/`、`definitions/` |

### 2.2 服務模板

```lua
--!strict
local CombatService = {}

function CombatService.Init(deps: { [string]: any })
    -- 只做初始化，不 yield、不連線事件
end

function CombatService.Start()
    -- 連線事件、啟動迴圈
end

function CombatService.Destroy()
    -- 清理連線、執行緒、Instance
end

return CombatService
```

- `Init` 不 yield；需要等待的資源在 `Start` 處理。
- 服務之間透過 `ServiceRegistry` 取得依賴，不互相 `require` 造成循環。
- 事件用 `Signal`；連線回傳 `RBXScriptConnection`，由 Trove 管理。

## 3. 遠端事件規範

- 所有遠端集中定義在 `src/shared/core/Net/Remotes.lua`（Phase 1），伺服器建立、客戶端取得。
- 命名 `Domain_Action`；不要用 `RemoteEvent1`。
- 每個遠端都要有：payload schema、rate limit、狀態檢查、錯誤碼。
- 優先用 `RemoteEvent`；只有需要回傳值才用 `RemoteFunction`，且要有 timeout。
- 只影響視覺的資料可用 `UnreliableRemoteEvent`；傷害／獎勵一律可靠事件。
- 不在遠端 handler 中 yield 太久；長任務丟到 `task.spawn` 並回傳「處理中」。
- 客戶端不可傳送：傷害、價格、獎勵數量、其他玩家 ID（除非是合法的互動目標）、任意 Instance。

## 4. 資料與 ID

- 所有定義 ID **一旦發布不可改名**；要改名就新增 ID + 遷移。
- 顯示名稱、描述、圖示放定義；不要寫死在 UI。
- `design/balance/*.csv` 是數值的 review 來源；執行期讀 `src/shared/definitions`，兩者由 `tools/export_balance.py`（Phase 1）同步。
- 新增欄位要考慮舊資料：schema 版本 +1，寫遷移。
- 不在 Profile 存 Instance、Function、Thread、CFrame（除非必要且可序列化）。
- Profile 只存 ID、數量、狀態、時間戳；不存模型。

## 5. Git 與協作

- 主分支 `main`，保護：PR + CI 通過 + 1 review。
- 分支：`feat/xxx`、`fix/xxx`、`docs/xxx`、`chore/xxx`。
- Commit：`feat(combat): add parry window`、`fix(data): correct skill cooldown`。
- PR 要寫：目的、變更、測試、風險、截圖（UI）。
- 不 commit：`packages/`、`build/`、`.rbxl`、`.rbxm`、暫存檔、資產二進位。
- 大型資產放 Roblox Cloud / Group Assets；`assets/manifest.csv` 記錄 ID。
- 每週五建立 `backup/` 本機 `.rbxl` 快照（不進 Git）。
- 文件與程式同一個 PR 更新；不要「之後補文件」。

## 6. 測試規範

- 每個純邏輯模組有對應 `tests/`（Jest-Lua 或 Lune）。
- 每個 Phase 有手動測試清單（`14-LIVEOPS-QA.md`）。
- 修改戰鬥數值要附「前後對比」與預期影響。
- 修改遠端要附「惡意輸入」測試。
- 修改資料 schema 要附遷移測試與回滾方案。
- CI 必須跑：格式、lint、型別、資料驗證、build。
- 不在正式環境測試資料遷移；用 staging place。

## 7. 安全規則（寫程式時）

- 伺服器是唯一權威；客戶端只做預測與顯示。
- 所有遠端：型別、範圍、頻率、狀態、所有權、距離。
- 不信任 `Humanoid.Health` 的客戶端變化；用伺服器屬性。
- 不把 API key、Webhook、Secret 放 `ReplicatedStorage`、`StarterGui`、`Workspace`。
- 外部 API 用 `HttpService:GetSecret`；只在伺服器呼叫。
- 管理員指令要檢查群組等級＋白名單＋審計。
- 玩家文字一律 `TextService:FilterStringAsync`。
- 付費／獎勵要冪等；`ProcessReceipt` 只發一次。

## 8. 在地化

- 所有玩家可見字串用 key：`ui.hud.health`、`npc.teacher_magic.greet_01`。
- 不拼接句子；用參數 `{name}`、`{count}`。
- 中文與英文長度差 30–50%；UI 要留彈性。
- 不在程式碼寫死中文（除了 debug log）。
- 新增 key 要同步 `LocalizationTable`（Phase 1 建）。
- 專有名詞用詞彙表；不同譯名要統一。

## 9. 資產

- 命名：`env_`、`char_`、`prop_`、`weapon_`、`vfx_`、`ui_`、`sfx_`、`mus_`。
- 每個資產在 `assets/manifest.csv` 有：`asset_id`、`type`、`name`、`source`、`license`、`uploaded_by`、`status`、`notes`。
- 只使用有授權的資產；不確定就標 `blocked`。
- 面數／材質預算見 `04-WORLD-ART.md`。
- 匯入前檢查：比例、pivot、collision、命名、材質。
- 不把未壓縮的 4K 貼圖直接上傳。

## 10. Definition of Done

一個功能「完成」必須同時滿足：

- [ ] 程式碼通過 `--!strict`、StyLua、Selene、CI。
- [ ] 有單元測試或手動測試步驟。
- [ ] 有對應文件（資料、流程、介面）。
- [ ] 有在地化 key（繁中＋英文）。
- [ ] 手機與 PC 都能操作（若涉及 UI）。
- [ ] 有錯誤處理與日誌，不是裸 `pcall`。
- [ ] 有安全檢查（若涉及遠端／資料／付費）。
- [ ] 有效能檢查（若涉及迴圈／VFX／大量 Instance）。
- [ ] 已 review，沒有未處理的 TODO 或 `print`。
- [ ] 已更新 `16-CHECKLIST.md` 狀態。

## 11. 文件維護

- 每次改系統，先改文件再改程式（或同一個 PR）。
- 文件中的數值要與 CSV 一致；不一致時以 CSV 為準，文件標「見 CSV」。
- 過期內容標 `[已過期]` 並連到新文件，不要直接刪除。
- 每季度檢查一次：世界觀 canon、路線圖、風險、決策記錄。

## 12. 禁止事項（總結）

1. 不在客戶端計算或決定傷害／獎勵／價格。
2. 不把 Secret 放進共享容器或 Git。
3. 不擅自新增世界觀 canon。
4. 不使用付費隨機（首發）。
5. 不在遊戲內顯示站外 URL。
6. 不使用無授權資產。
7. 不把 `.rbxl`／`Packages` commit 進 Git。
8. 不跳過測試直接發布。
