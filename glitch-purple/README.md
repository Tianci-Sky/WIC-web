# GLITCH PURPLE — 開發總規劃 v2.0

> Wish Contract（WIC）原創 Roblox 企劃  
> 平台：Roblox Studio / Luau  
> 文件狀態：Phase 0（規劃與骨架規格）  
> 最後更新：2026-12-16

---

## 這是什麼

這份 repository 是《Glitch Purple》的**開發總規劃**，不是可遊玩的遊戲本體。內容把 v1.1 藍圖的 25 個模組拆成 13 個領域、45+ 個服務／控制器，並補上 v1.1 沒有的：遠端驗證層、資料 schema、網站許願閘道、資產管線、測試策略、上線合規與 200+ 項工作清單。

**Phase 0 的邊界：**
- ✅ 規格文件、平衡資料表、流程圖、backlog、專案設定檔、網站 API 規格
- ❌ 不包含遊戲系統程式（`src/` 只有資料夾與 `.gitkeep`）
- ❌ 不包含 Roblox 發布、資產上傳、線上網站改動

Phase 1 起才會建立 Bootstrap、角色控制、鏡頭、輸入、Data 骨架與 CI 實作。

---

## 先讀哪幾份

| 你的目的 | 依序讀 |
|---|---|
| 快速掌握全貌 | `docs/00-INDEX.md` → `docs/01-VISION-LOOP.md` → `docs/15-ROADMAP.md` |
| 我知道要做什麼，只想知道我要做什麼 | `docs/16-CHECKLIST.md` |
| 我要開始寫程式 | `docs/08-ARCHITECTURE.md` → `docs/07-DATA-PERSISTENCE.md` → `docs/10-SECURITY.md` → `docs/09-PROJECT-STRUCTURE.md` |
| 我要做美術／世界觀 | `docs/04-WORLD-ART.md` → `docs/03-ACADEMY-CODEX.md` |
| 我要接網站 | `docs/13-WEBSITE.md` → `website/api/openapi.yaml` |
| 我要調戰鬥數值 | `docs/02-COMBAT.md` → `design/balance/*.csv` |
| 我要管進度與風險 | `docs/15-ROADMAP.md` → `docs/17-TEAM-RISKS-DECISIONS.md` |
| 我要看完整總規劃或財政分配 | `docs/GlitchPurple-完整遊戲開發計劃-v2.0.md` → `docs/WIC-財政架構-v1.0.md` |

---

## 目錄結構

```text
glitch-purple/
├─ docs/                  # 00–18 規格、START-HERE、完整總規劃書、財政架構（md＋docx）
├─ design/
│  ├─ balance/            # 11 張平衡 CSV（單一數值來源）
│  ├─ flows/              # Mermaid 流程圖
│  └─ lore/               # 世界觀骨架（全部待 Season 定案）
├─ backlog/               # 140 條 backlog 與里程碑
├─ src/                   # Phase 1 起放 Luau 程式（目前只有 .gitkeep）
├─ tests/                 # Phase 1 起放單元／整合測試
├─ tools/                 # 驗證與資料匯出腳本
├─ assets/manifest.csv    # 資產 ID／來源／授權清單（二進位檔不進 Git）
├─ website/               # 網站 IA、OpenAPI、內容同步、安全規格
├─ default.project.json   # Rojo 映射
├─ rokit.toml             # 工具鏈版本
├─ wally.toml             # 套件依賴
├─ selene.toml / .stylua.toml / .luaurc
└─ .github/workflows/ci.yml
```

### 為什麼程式在 `src/`，不在 Studio Explorer 手動建

v1.1 的目錄是「Studio 裡的樣子」；實際開發要用 Rojo 把 `src/` 同步進 Studio，才能有 Git、PR、CI、多人協作與可回滾的程式歷史。**美術與場景仍然在 Studio 內製作**，不進 Git；用 `assets/manifest.csv` 記錄資產 ID 與授權。

---

## 專案目前狀態

| 項目 | 狀態 |
|---|---|
| Phase 0 文件 | 完成（見 `docs/00-INDEX.md` 狀態表） |
| 平衡 CSV | 完成第一版，Phase 1 起用 `tools/validate_phase0.py` 驗證 |
| 專案骨架 | 設定檔與資料夾完成；尚無遊戲程式 |
| 網站規格 | 完成 IA／API／同步／安全規格；線上網站已上線並持續更新（原始碼：GitHub `WIC-Website`） |
| 工具鏈 | 已安裝（Rokit／Rojo／Wally／StyLua／Selene／luau-lsp／Lune）；`rojo build` 骨架已可產出 |
| Roblox 體驗 | 尚未建立 Group／Experience |

---

## 快速開始（Phase 1）

```powershell
# 1. 安裝 Rokit（會修改使用者工具目錄，先確認）
Invoke-RestMethod https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.ps1 | Invoke-Expression

# 2. 安裝本專案工具鏈
rokit install

# 3. 安裝 Wally 套件
wally install

# 4. 產生 Rojo sourcemap 與建置
rojo sourcemap default.project.json -o sourcemap.json
rojo build default.project.json -o build/GlitchPurple.rbxlx
```

> 工具鏈已安裝並可執行 `rojo build`（目前只有骨架）；Phase 1 起用同一流程建置與測試。

---

## 重要原則

1. **伺服器權威**：傷害、獎勵、學習、抽取、存檔修改一律由伺服器決定。
2. **單一真相**：數值只改 `design/balance/*.csv` 對應的 definition，不在多處複製。
3. **三線分離**：普攻模式、武器、異能各自有資料與服務，不互相寫死。
4. **沒有 canon 就不寫死**：世界觀未定案的地方一律 `[待世界觀確認]`，由 Season Frost 定案。
5. **先垂直切片**：P0–P4 + 1 堂課先做成好玩、穩定、可測試，再擴 1.0。

---

## 更新與上傳（GitHub）

- 文件 repo：<https://github.com/Tianci-Sky/WIC-web>（文件放在 `glitch-purple/` 資料夾）
- 網站 repo：<https://github.com/Tianci-Sky/WIC-Website>（public，含 `out/` 靜態輸出）
- 本機只保留這一個 `glitch-purple/` 資料夾（唯一工作副本）。
- **每次更新文件後**：重新產生對應 `.docx`（`python tools/md_to_docx.py`）→ 執行 `python tools/publish_wic_web.py "commit 訊息"`（自動把本資料夾同步到 WIC-web 的 `glitch-purple/`、commit、push）。
- **每次更新網站後**：`npm run build` → 同步到網站 repo → commit / push → 部署 Cloudflare。

---

## 聯絡與歸屬

- 工作室：Wish Contract（WIC）
- 美術／世界觀：Season Frost
- 技術／UI／網站：Sky Tianci
- 網站：<https://wishcontract.dpdns.org>
- 本文件與企劃：© 2026 Wish Contract
