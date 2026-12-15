# 00 — 總索引與模組追蹤矩陣

> 狀態：Phase 0 完成｜擁有者：共同｜最後更新：2026-12-16

## 1. 這份文件的作用

- 讓你知道 **19 份主文件（00–18）＋ START-HERE、完整總規劃書、財政架構**分別解決什麼問題、先讀哪份。
- 把 v1.1 的 **25 個模組**一一對到領域、服務、文件，沒有漏掉。
- 提供名詞表與 Phase 0 驗收方式。
- 不是遊戲設計的替代品；細節在對應文件。

## 2. Phase 0 交付內容

| 類別 | 數量 | 位置 |
|---|---|---|
| 主文件 | 19 份（00–18） | `docs/` |
| 入口與延伸文件 | START-HERE、完整總規劃書 v2.0、財政架構 v1.0（各有 md＋docx） | `docs/` |
| 平衡資料 | 11 張 CSV | `design/balance/` |
| 流程圖 | 6 張 Mermaid | `design/flows/` |
| 世界觀骨架 | 12 章 | `design/lore/world-bible-skeleton.md` |
| Backlog | 140 條 | `backlog/backlog.csv` |
| 里程碑 | M0–M10 | `backlog/milestones.md` |
| 工作清單 | 280+ 項 | `docs/16-CHECKLIST.md` |
| 專案骨架 | Rojo／Rokit／Wally／CI | 根目錄 |
| 網站規格 | IA／OpenAPI／同步／安全 | `website/` |
| 驗證腳本 | Phase 0 檢查 | `tools/validate_phase0.py` |

## 3. 閱讀路徑

| 角色／目的 | 依序讀 |
|---|---|
| 第一次接觸 | 00 → 01 → 15 → 16 |
| 程式 | 08 → 07 → 10 → 09 → 02 |
| 美術／世界觀 | 04 → 03 → 01 → 12 |
| 網站 | 13 → `website/README.md` → `website/api/openapi.yaml` |
| 平衡 | 02 → 06 → `design/balance/*.csv` |
| 專案管理 | 15 → 16 → 17 → `backlog/` |
| 完整總規劃／財政分配 | `GlitchPurple-完整遊戲開發計劃-v2.0.md` → `WIC-財政架構-v1.0.md` |

## 4. 文件狀態

| 文件 | 內容 | 狀態 |
|---|---|---|
| `00-INDEX.md` | 索引、25 模組追蹤、名詞 | 完成 |
| `01-VISION-LOOP.md` | 定位、受眾、支柱、首次 10 分鐘、循環、KPI | 完成 |
| `02-COMBAT.md` | 三線戰鬥框架、frame data、傷害、防禦、PvP（Boss 暫擱置） | 完成 |
| `03-ACADEMY-CODEX.md` | 6 門課程、課堂腳本、考核、Codex、世界觀骨架 | 完成 |
| `04-WORLD-ART.md` | 6 區座標、串流、美術方向、168 資產（含 UI 60＋行銷 13；核心 3D 95 件）、預算 | 完成 |
| `05-WISH-AI.md` | 許願 UX、本地匹配、閘道、審核、隱私、失敗模式 | 完成 |
| `06-PROGRESSION-ECONOMY.md` | 等級、精通、貨幣、商店、免費抽、商業化 | 完成 |
| `07-DATA-PERSISTENCE.md` | Profile schema、存檔、遷移、備份、刪除 | 完成 |
| `08-ARCHITECTURE.md` | 服務／控制器、Net、資料流、錯誤、Config | 完成 |
| `09-PROJECT-STRUCTURE.md` | Rojo 映射、Studio 工作流、環境、CI | 完成 |
| `10-SECURITY.md` | 威脅模型、遠端矩陣、限流、Secrets、購買 | 完成 |
| `11-UIUX-LOCALIZATION.md` | 20+ 畫面、HUD、輸入、token、在地化 | 完成 |
| `12-AUDIO.md` | 音訊物件、8 音樂、120 SFX、動態音樂 | 完成 |
| `13-WEBSITE.md` | 現況、IA、API、同步、OAuth、合規 | 完成 |
| `14-LIVEOPS-QA.md` | 遙測、管理、發布、事故、測試、上線 | 完成 |
| `15-ROADMAP.md` | P0–P10、工作量、日曆情境、閘門 | 完成 |
| `16-CHECKLIST.md` | 280+ 項工作，owner／phase／驗收 | 完成 |
| `17-TEAM-RISKS-DECISIONS.md` | RACI、風險、15 決策、假設 | 完成 |
| `18-CONVENTIONS.md` | Luau 風格、命名、Git、DoD | 完成 |
| `START-HERE.md` | 第一天上手入口（Word／Markdown／資料表三種入口） | 完成 |
| `GlitchPurple-完整遊戲開發計劃-v2.0.md` | 完整總規劃書 v2.0（含 §12.4 財政架構摘要） | 完成 |
| `WIC-財政架構-v1.0.md` | 淨收入分配、公費、風險基金、組員池 | 已定案（2026-12-15） |

## 5. 25 模組追蹤矩陣

| # | v1.1 模組 | 領域 | 主要服務／控制器 | 文件 | 狀態 |
|---|---|---|---|---|---|
| 01 | Core Framework | D0 | Core、Config、Flags、Logger | 08 | 規格完成 |
| 02 | Player System | D1 | PlayerService | 08、07 | 規格完成 |
| 03 | Character System | D1 | CharacterService、StatsService | 08、02 | 規格完成 |
| 04 | Input & Camera | D0、D1 | InputController、CameraController | 08、11 | 規格完成 |
| 05 | Basic Attack System | D2 | BasicAttackService | 02 | 規格完成 |
| 06 | Weapon System | D2 | WeaponService | 02、06 | 規格完成 |
| 07 | Combat System | D2 | CombatService、Hitbox、Damage | 02 | 規格完成 |
| 08 | Ability System | D2 | AbilityService、SkillExecutor | 02 | 規格完成 |
| 09 | Wish & AI System | D7 | WishService、Matcher、GatewayClient | 05 | 規格完成 |
| 10 | Academy System | D3 | AcademyService、LessonService、ExamService | 03 | 規格完成 |
| 11 | NPC System | D8 | NPCService、DialogueService、ShopNPC | 03、04 | 規格完成 |
| 12 | Enemy & Boss System | D8 | EnemyService、BossService、Loot | 02 | 規格完成 |
| 13 | World & Map System | D4 | WorldService、ZoneService、DayNight | 04 | 規格完成 |
| 14 | Exploration System | D4 | ExplorationService、Interactable | 04 | 規格完成 |
| 15 | Audio & Music System | D0 | AudioController、AudioCatalog | 12 | 規格完成 |
| 16 | Visual & Animation System | D0、D2 | VFXController、AnimationService | 02、04 | 規格完成 |
| 17 | UI & UX System | D0 | UIController、UI components | 11 | 規格完成 |
| 18 | Multiplayer System | D9 | PartyService、Matchmaking、Teleport | 14 | 規格完成 |
| 19 | Data & Persistence | D0、D5 | DataService、ProfileStore | 07 | 規格完成 |
| 20 | Inventory & Economy | D5 | InventoryService、Wallet、Shop、Gacha | 06 | 規格完成 |
| 21 | Progression System | D5 | ProgressionService、Quest、Mastery | 06 | 規格完成 |
| 22 | World Codex System | D6 | CodexService、Reading、Unlock、Search | 03 | 規格完成 |
| 23 | Social System | D9 | SocialService、Chat、Emote、Leaderboard | 14 | 規格完成 |
| 24 | Live Operations & Admin | D10 | AdminService、EventService、Analytics | 14 | 規格完成 |
| 25 | Security, Performance & Localization | D11 | RemoteValidator、RateLimiter、Localization | 10、11 | 規格完成 |

> 狀態「規格完成」= Phase 0 文件與資料完成，程式尚未實作（Phase 1 起）。

## 6. 領域

| 代號 | 領域 | 對應模組 |
|---|---|---|
| D0 | Foundation | 01、04、15、16、17 |
| D1 | Player / Character | 02、03、04 |
| D2 | Combat | 05、06、07、08、16 |
| D3 | Academy | 10 |
| D4 | World / Exploration | 13、14 |
| D5 | Economy / Progression | 19、20、21 |
| D6 | Codex | 22 |
| D7 | Wish | 09 |
| D8 | NPC / Enemy | 11、12 |
| D9 | Social / Multiplayer | 18、23 |
| D10 | LiveOps | 24 |
| D11 | Security / Performance / Localization | 25 |
| D12 | Web | 新增（網站、閘道、OAuth） |

## 7. 名詞表

| 名詞 | 意思 |
|---|---|
| 普攻模式（Style） | NPC 傳授的普通攻擊方式；決定連段、動畫、距離 |
| 武器（Weapon） | 提供數值、被動、外觀；需與模式相容 |
| 異能（Ability） | 許願取得的元素能力，含 4 個技能 |
| 技能（Skill） | 異能底下的具體招式；有冷卻、能量 |
| 許願契約（Wish Contract） | 玩家輸入願望、系統匹配異能的流程 |
| 精通（Mastery） | 普攻 F–S／異能 1–10 的成長 |
| 學院（Academy） | 首發主要地圖與活動中心 |
| Codex | 世界知識資料庫；遊戲內圖書館＋網站公開子集 |
| 垂直切片（Vertical Slice） | 可玩的最小完整體驗（P0–P4＋1 堂課） |
| 會話鎖（Session Lock） | 同帳號同時只有一個伺服器能寫存檔 |
| 遠端事件（Remote） | 客戶端與伺服器之間的訊息 |
| 伺服器權威 | 傷害、獎勵、價格、存檔由伺服器決定 |
| 付費隨機（Paid Random） | 用 Robux／付費貨幣抽取隨機物品；首發不做 |
| WIC | Wish Contract，工作室名稱 |

## 8. Phase 0 驗收

```powershell
python tools/validate_phase0.py
```

檢查：
- 19 份主文件存在、非空。
- 11 張 CSV 欄位、ID 唯一、交叉引用。
- 140 條 backlog、280+ checklist、6 張流程圖。
- JSON 設定可解析；OpenAPI 有主要端點。
- Markdown 相對連結可解析。
- 25 個模組全部在追蹤矩陣。

## 9. 下一步（Phase 1）

1. 安裝 Rokit／Rojo／Wally／StyLua／Selene／luau-lsp。
2. `rojo build` 驗證骨架。
3. 建立 Bootstrap、ServiceRegistry、Net、DataService。
4. 角色、鏡頭、輸入、HUD shell。
5. 第一個存檔測試。
6. 建立 CI 完整步驟。

## 10. 待確認（會影響 Phase 1）

- [ ] 每週投入時數（D1；目前假設各 10–20 小時）。
- [x] 網站 repo 已取得（D6）：<https://github.com/Tianci-Sky/WIC-Website>（本機 `wishcontract-website-v0.5`）。
- [ ] 是否支援 Console（影響 UI／測試）。
- [ ] 是否接受目前 13+／Mild 方向（D9）。
