# 開始第一天：你要做什麼、在哪裏看

> 狀態：Phase 0 → Phase 1 之間的執行入口  
> 最後更新：2026-11-28  
> 適用對象：Sky（技術）與 Season（美術／世界觀）

---

## 1. 三十秒版

| 你是誰 | 今天先做 | 在哪裏看 |
|---|---|---|
| **Sky** | ① 讀「A0 十件事」 ② 開 Roblox 帳號設定與 ID 驗證 ③ 建 Group／Experience ④ 裝工具鏈 ⑤ 建 GitHub repo | Word 版 [16-CHECKLIST.docx](16-CHECKLIST.docx) 的「A0」章節 |
| **Season** | ① 讀美術方向與調色盤 ② 做 mood board ③ 寫世界觀 3 章 | [04-WORLD-ART.docx](04-WORLD-ART.docx) → [design/lore/world-bible-skeleton.md](../design/lore/world-bible-skeleton.md) |
| **兩人一起** | ① 確認 15 個決策 ② 約每週五試玩 ③ 簽收益／IP 協議 | [17-TEAM-RISKS-DECISIONS.docx](17-TEAM-RISKS-DECISIONS.docx) 的「決策記錄」 |

---

## 2. 在哪裏看：三種入口

### 入口 A：Word 文件（最適合閱讀與開會）

位置：`C:\Users\Sky Tang\Documents\deepseek-harness\default-workspace\glitch-purple\docs\`

按順序開：
1. [00-INDEX.docx](00-INDEX.docx)：全貌、25 模組追蹤、名詞。
2. [01-VISION-LOOP.docx](01-VISION-LOOP.docx)：遊戲是什麼、玩家前 10 分鐘看到什麼。
3. [16-CHECKLIST.docx](16-CHECKLIST.docx)：**你要做的每一件事**，從「A0 最先做的 10 件事」開始。
4. [15-ROADMAP.docx](15-ROADMAP.docx)：里程碑、工作量、時程情境。
5. 之後按需要開：[02-COMBAT.docx](02-COMBAT.docx)（戰鬥數值）、[03-ACADEMY-CODEX.docx](03-ACADEMY-CODEX.docx)（課程與圖書館）、[04-WORLD-ART.docx](04-WORLD-ART.docx)（地圖與美術）、[13-WEBSITE.docx](13-WEBSITE.docx)（網站）。

### 入口 B：Markdown 原始檔

位置：`glitch-purple\docs\*.md`（每個 docx 都有一個同名 `.md`）。

- 改內容要改 `.md`，再執行 `python tools/md_to_docx.py` 重新產生 docx。
- 用 VS Code 開整個 `glitch-purple` 資料夾即可。

### 入口 C：數值表與 backlog

| 看什麼 | 打開 |
|---|---|
| 普攻模式、武器、技能、經濟數字 | [design/balance/attack_styles.csv](../design/balance/attack_styles.csv) 等同資料夾 10 張 CSV |
| 每一條工作 | [backlog/backlog.csv](../backlog/backlog.csv)（140 條） |
| 里程碑 | [backlog/milestones.md](../backlog/milestones.md) |
| 世界觀骨架 | [design/lore/world-bible-skeleton.md](../design/lore/world-bible-skeleton.md) |
| 網站 API 規格 | [website/api/openapi.yaml](../website/api/openapi.yaml) |

---

## 3. 玩家第一次進遊戲會看到什麼（先讀這段再動手）

60 秒摘要：出生 → 訓練場 → 學徒手 → 打假人 → 許願 → 水異能 → 第一堂課 → 自由探索。

完整流程與時間點見 [01-VISION-LOOP.docx](01-VISION-LOOP.docx) 第 5 節「首次 10 分鐘」。

---

## 4. Sky 的第一天（照順序做）

### 上午：帳號與地基

1. **確認 15 個決策**  
   打開 [17-TEAM-RISKS-DECISIONS.docx](17-TEAM-RISKS-DECISIONS.docx)，逐項在「決策記錄」寫下日期與批准人。目前可用預設值開始，先確認 D1（每週投入）、D2（1.0 範圍）、D4（商業化）、D6（網站 repo）。

2. **Roblox 帳號設定**  
   - 開 2FA、驗證 email。  
   - 開始 ID verification（音訊上傳、DevEx、16+ 社交連結都需要）。  
   - 位置：Roblox 帳號設定 → 安全 / 驗證。

3. **建立 Group 與 Experience**  
   - 建 Group「Wish Contract」；  
   - 建 Experience「Glitch Purple」；  
   - 建 Development place，開 Team Create；  
   - 邀請 Season 進 Group／Team Create。  
   - 一個 place 放在哪裏：Creator Hub → Creations → New Experience → 進入 Studio。

4. **建立環境**  
   Development／Staging／Production 三個 place 分開（見 [09-PROJECT-STRUCTURE.docx](09-PROJECT-STRUCTURE.docx) 第 4 節）。

### 下午：工具鏈與 repo

5. **安裝工具鏈**（會修改你的使用者目錄，先確認再執行）

```powershell
# 1) Rokit（Roblox 工具管理器）
Invoke-RestMethod https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.ps1 | Invoke-Expression

# 2) 進專案資料夾
cd "C:\Users\Sky Tang\Documents\deepseek-harness\default-workspace\glitch-purple"

# 3) 安裝專案工具（rojo / wally / stylua / selene / luau-lsp / lune）
rokit install

# 4) 安裝 Wally 套件
wally install

# 5) 驗證骨架能建置（目前沒有程式，會產生空骨架）
rojo build default.project.json -o build/GlitchPurple.rbxlx
```

6. **建 GitHub repo**  
   - 把 `glitch-purple` push 上去；  
   - 開 branch protection（main 需要 PR）；  
   - 確認 CI 跑 `tools/validate_phase0.py` 成功。  
   - 步驟與分支規則見 [09-PROJECT-STRUCTURE.docx](09-PROJECT-STRUCTURE.docx) 第 6 節。

7. **網站 repo**  
   - 找到 `wishcontract.dpdns.org` 的原始碼在哪個 repo／主機（目前本機沒有）；  
   - 取得部署權限（Cloudflare／GitHub）；  
   - 這是 W0 阻塞項，見 [13-WEBSITE.docx](13-WEBSITE.docx) 第 1 節。

### 晚上：10 個 UI wireframe

8. 按 [11-UIUX-LOCALIZATION.docx](11-UIUX-LOCALIZATION.docx) 的「畫面清單」，先畫 10 個：  
   HUD、許願輸入、契約結果、課程覆蓋層、考核、Codex 書架、Codex 閱讀、商店、背包、設定。  
   用 Figma／PowerPoint／紙都可以；目標是「手機上不擋視線」。

---

## 5. Season 的第一天（照順序做）

1. **讀美術方向**：[04-WORLD-ART.docx](04-WORLD-ART.docx) 第 5 節「美術方向」與調色盤。  
2. **20 張 mood board**：貴族魔法學院、月光、紫晶、故障點綴；收集參考圖，標註「要」與「不要」。  
3. **調色盤定案**：目前 8 色（深紫／故障洋紅／月銀／黃銅／午夜藍／奧術青／玫瑰石英／虛空黑），可在 [04-WORLD-ART.docx](04-WORLD-ART.docx) 調整。  
4. **世界觀 3 章**：打開 [design/lore/world-bible-skeleton.md](../design/lore/world-bible-skeleton.md)，先寫「魔法本質」「學院歷史」「紫晶與故障」。  
   - 只寫 draft；`[待確認]` 不用急着填。  
   - 不要發明地名／人名到處用；先在工作稿裡試。  
5. **60+ 件資產清單**：[docs/16-CHECKLIST.docx](16-CHECKLIST.docx) B 章「核心 3D 資產清單」；每件標優先級與 owner。  
6. **校園 blockout**（等 Sky 建好 place 後）：按 [04-WORLD-ART.docx](04-WORLD-ART.docx) 第 3 節的 6 區規格，用 Part 拉灰色盒子。

---

## 6. 第一週結束時應該有的東西

- [ ] Group／Experience／Team Create 可同步。
- [ ] 工具鏈安裝完成，`rojo build` 成功。
- [ ] GitHub repo 有 CI，PR 會跑。
- [ ] 15 個決策有記錄（至少 D1、D2、D4、D6）。
- [ ] 網站 repo 找到或決定重建。
- [ ] 20 張 mood board＋調色盤定案。
- [ ] 世界觀 3 章 draft。
- [ ] 10 個 UI wireframe。
- [ ] 每週五試玩已預約。

> 以上第 8 項整理自 [16-CHECKLIST.docx](16-CHECKLIST.docx) 的「A0. 最先做的 10 件事」，逐項打勾即可。

---

## 7. 不要現在做

- 不要開始做王都、城堡、付費抽卡、交易。  
- 不要一次做 25 個模組；先垂直切片（P0–P4＋1 堂課）。  
- 不要用手動在 Studio 建 `src` 對應的資料夾（會被 Rojo 覆蓋）。  
- 不要在世界觀還沒定案時把地名寫進 UI、Codex、網站。  
- 不要在遊戲內放網站 URL。  

---

## 8. 有問題時看哪份

| 問題 | 文件 |
|---|---|
| 這個遊戲到底是什麼？ | [01-VISION-LOOP.docx](01-VISION-LOOP.docx) |
| 戰鬥怎麼算傷害？ | [02-COMBAT.docx](02-COMBAT.docx) |
| 課怎麼上？圖書館怎麼用？ | [03-ACADEMY-CODEX.docx](03-ACADEMY-CODEX.docx) |
| 學校怎麼建、在哪？ | [04-WORLD-ART.docx](04-WORLD-ART.docx) |
| 許願 AI 怎麼運作？ | [05-WISH-AI.docx](05-WISH-AI.docx) |
| 金幣／學分／抽卡 | [06-PROGRESSION-ECONOMY.docx](06-PROGRESSION-ECONOMY.docx) |
| 存檔格式、遷移 | [07-DATA-PERSISTENCE.docx](07-DATA-PERSISTENCE.docx) |
| 程式架構、遠端事件 | [08-ARCHITECTURE.docx](08-ARCHITECTURE.docx) |
| 專案結構、Rojo | [09-PROJECT-STRUCTURE.docx](09-PROJECT-STRUCTURE.docx) |
| 防作弊、驗證 | [10-SECURITY.docx](10-SECURITY.docx) |
| UI、手機、翻譯 | [11-UIUX-LOCALIZATION.docx](11-UIUX-LOCALIZATION.docx) |
| 音樂音效 | [12-AUDIO.docx](12-AUDIO.docx) |
| 網站、許願閘道 | [13-WEBSITE.docx](13-WEBSITE.docx) |
| 上線、測試 | [14-LIVEOPS-QA.docx](14-LIVEOPS-QA.docx) |
| 什麼時候做得完 | [15-ROADMAP.docx](15-ROADMAP.docx) |
| 分工、風險、決策 | [17-TEAM-RISKS-DECISIONS.docx](17-TEAM-RISKS-DECISIONS.docx) |
| 命名、程式風格 | [18-CONVENTIONS.docx](18-CONVENTIONS.docx) |
