# 09 — 專案結構、Rojo 與 Studio 工作流

> 狀態：Phase 0 定案｜擁有者：Sky｜最後更新：2026-11-28

## 1. Repository 結構

```text
glitch-purple/
├─ .github/
│  └─ workflows/ci.yml
├─ docs/                     # 00–18 文件＋START-HERE、總規劃書、財政架構（md＋docx）
├─ design/
│  ├─ balance/               # 11 張數值 CSV
│  ├─ flows/                 # Mermaid
│  └─ lore/                  # 世界觀（Season 主筆）
├─ backlog/
│  ├─ backlog.csv
│  └─ milestones.md
├─ src/
│  ├─ replicatedfirst/
│  │  └─ .gitkeep
│  ├─ shared/
│  │  ├─ core/
│  │  ├─ definitions/
│  │  ├─ types/
│  │  └─ util/
│  ├─ server/
│  │  ├─ bootstrap.server.lua   # Phase 1
│  │  ├─ services/
│  │  └─ security/
│  └─ client/
│     ├─ bootstrap.client.lua   # Phase 1
│     ├─ controllers/
│     └─ ui/
├─ tests/
├─ tools/
├─ assets/
│  └─ manifest.csv           # 資產 ID／授權；二進位不進 Git
├─ website/
│  ├─ README.md
│  ├─ pages.md
│  ├─ content-sync.md
│  ├─ security.md
│  └─ api/openapi.yaml
├─ default.project.json
├─ rokit.toml
├─ wally.toml
├─ selene.toml
├─ .stylua.toml
├─ .luaurc
├─ .gitignore
└─ README.md
```

## 2. Rojo 映射

`default.project.json` 把 `src/` 映射進 Studio：

| 磁碟 | Studio |
|---|---|
| `src/replicatedfirst` | `ReplicatedFirst` |
| `src/shared` | `ReplicatedStorage.Shared` |
| `src/server`（含 bootstrap） | `ServerScriptService.Server` |
| `src/client`（含 bootstrap） | `StarterPlayer.StarterPlayerScripts.Client` |
| `ReplicatedStorage.Remotes` | 執行時由 `Net` 建立 |
| `Workspace.World` | 美術在 Studio 建，不進 Git |

**不要**把 `Workspace` 指到 `src`；場景是美術資產，不是程式。

## 3. Studio 工作流

1. 建立 **Development place**（私人）與 **Staging place**（測試）與 **Production place**（正式）。
2. 在 Studio 安裝 Rojo 插件，連到 `default.project.json`。
3. 程式由 Rojo 同步；美術由 Team Create 同步。
4. **不要在 Studio 手動改 `src` 對應的資料夾**；會被 Rojo 覆蓋。
5. 美術／場景改動完成後，按 `Publish to Roblox` 到 Development place；不要直接改 Production。
6. 發布流程：PR → CI → build `.rbxlx` → 在 Development 測試 → Staging 測試 → Production 發布。
7. `.rbxl`／`.rbxlx` 不進 Git；每週五匯出備份到 `backups/`（本機或雲端，不進 Git）。

## 4. 環境

| 環境 | 用途 | DataStore | 誰能發布 |
|---|---|---|---|
| Dev | 個人開發、快速迭代 | 關閉或獨立 store | Sky、Season（Team Create） |
| Staging | 多人測試、資料遷移演練 | 獨立 store | Sky |
| Production | 正式玩家 | 正式 store | Sky（雙人確認） |

- Staging 與 Production 用不同 place／universe；不要共用 DataStore。
- 在 Studio 測試 DataStore 要開「Enable Studio Access to API Services」；只在 Development 開。

## 5. 資產處理

- 模型、貼圖、音訊、動畫放 Roblox Cloud／Group Assets，不進 Git。
- `assets/manifest.csv` 每行一項：`asset_id,type,name,source,license,uploaded_by,status,notes`。
- 匯入後把 Asset ID 寫進 `src/shared/definitions`（或設定檔），不要寫死在多處。
- 大型場景用 `ModelStreamingMode`；不要把所有東西塞進一個 Model。
- 版本備份：每週 `.rbxl` 快照；重要美術節點另存 `.rbxm`。

## 6. 分支與 CI

- `main` 受保護；PR 需 CI 通過 + 1 review。
- CI（Phase 1 完整版）：
  1. `rokit install`
  2. `wally install`
  3. `stylua --check src tests`
  4. `selene src`
  5. `luau-lsp analyze --sourcemap=sourcemap.json src`
  6. `python tools/validate_definitions.py`（Phase 1）
  7. `rojo build default.project.json -o build/GlitchPurple.rbxlx`
  8. `lune run tests`（純邏輯）
- Phase 0 的 CI 只跑 `python tools/validate_phase0.py`，避免沒有程式時失敗。

## 7. 命名與路徑

- 服務：`src/server/services/CombatService.lua`
- 控制器：`src/client/controllers/CombatController.lua`
- 定義：`src/shared/definitions/AttackStyles.lua`
- 型別：`src/shared/types/Profile.lua`
- 測試：`tests/Combat/DamageMath.spec.lua`
- 工具：`tools/validate_phase0.py`

## 8. Phase 0 的檔案狀態

- `src/**` 只有 `.gitkeep` 與資料夾；沒有 Lua 程式。
- `default.project.json` 指向空資料夾；Phase 1 加入 bootstrap 後才 build。
- `rokit.toml`／`wally.toml` 版本是 baseline，Phase 1 用 `rokit install`／`wally install` 驗證並更新。
- `ci.yml` 只跑 Phase 0 驗證；Phase 1 再開完整步驟。

## 9. 驗收（Phase 1）

- [ ] `rojo build` 成功產出 `.rbxlx`。
- [ ] Studio 開啟後 `ReplicatedStorage.Shared`、`ServerScriptService.Server`、`StarterPlayerScripts.Client` 位置正確。
- [ ] 程式改動同步進 Studio，不需手動複製。
- [ ] 美術改動不會被 Rojo 覆蓋（Workspace 不在映射內）。
- [ ] CI 在 PR 上跑成功。
- [ ] 三個環境（Dev／Staging／Prod）分開。

## 10. 待確認

- [ ] 是否使用 Wally（目前是）或直接把套件 vendored？
- [ ] 是否使用 `luau-lsp` 的 sourcemap 做型別檢查（目前是）。
- [ ] 是否要把美術資產也做成 `.rbxm` 放 Git LFS？（目前不）
- [ ] 是否要讓 Season 直接 push `main`？（目前需要 PR review）
- [ ] 是否要把 `backups/` 放雲端（Google Drive／OneDrive）？
