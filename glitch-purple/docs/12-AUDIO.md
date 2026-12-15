# 12 — 音樂、音效與音訊架構

> 狀態：Phase 0 結構定案；曲目由共同創作｜擁有者：Season＋Sky｜最後更新：2026-11-28

## 1. 為什麼不用 Sound／SoundGroup

Roblox 已將 `Sound`、`SoundGroup`、`SoundEffect` 標為不建議，改用模組化音訊物件。本專案從第一天就用新架構，避免日後重寫。

| 物件 | 角色 | 用途 |
|---|---|---|
| `AudioPlayer` | 音源 | 載入 AssetId、播放、循環、音量 |
| `AudioEmitter` | 虛擬喇叭 | 3D 世界音效（腳步、NPC、技能） |
| `AudioListener` | 虛擬麥克風 | 跟隨相機 |
| `AudioDeviceOutput` | 實體輸出 | 玩家耳機／喇叭 |
| `AudioFader` | 音量控制 | 分類音量、淡入淡出 |
| `Wire` | 連接 | Player → Fader → Output；Player → Emitter → Listener |
| `AudioEqualizer`／`AudioReverb` | 效果 | 室內／洞穴（選用） |

```text
Music Player ──Wire──> Music Fader ──Wire──> AudioDeviceOutput
SFX Player ──Wire──> SFX Fader ──Wire──> AudioDeviceOutput
3D SFX Player ──Wire──> AudioEmitter ──> AudioListener ──Wire──> AudioDeviceOutput
```

- `AudioListener` 放在 `Camera` 或 `CurrentCamera`；不要放角色（否則轉鏡頭聲音不變）。
- 音樂與 UI 用 2D；世界音效用 3D Emitter。
- 音量分類：Master、Music、SFX、UI、Voice；玩家設定即時生效並存檔。

## 2. 音樂目錄（首發 8 首）

| ID | 曲目 | 情境 | 長度 | 循環 | 情緒 |
|---|---|---|---|---|---|
| `mus.main_theme` | Main Theme | 載入／主畫面 | 90s | 是 | 神秘、希望 |
| `mus.academy_day` | 學院白天 | 校園探索 | 120s | 是 | 明亮、貴族 |
| `mus.library` | 圖書館 | 圖書館／Codex | 90s | 是 | 安靜、鋼琴 |
| `mus.training` | 訓練場 | 練習／假人 | 80s | 是 | 節奏、緊張 |
| `mus.combat` | 戰鬥 | 一般戰鬥 | 90s | 是 | 打擊、弦樂 |
| `mus.boss` | Boss | 裂隙獸 | 120s | 是 | 合唱、壓迫 |
| `mus.victory` | 勝利 | Boss／考核完成 | 15s | 否 | 上揚 |
| `mus.menu` | 選單 | 設定／背包 | 60s | 是 | 低調、氛圍 |

**之後**：食堂、夜晚、王都、城堡、活動、節慶。

## 3. 音效目錄（約 120 個）

| 類別 | 數量 | 例子 |
|---|---|---|
| UI | 20 | 點擊、開關、確認、取消、錯誤、獎勵、升級、通知 |
| 普攻 | 18 | 6 模式 × 揮擊／命中／收招 |
| 異能 | 15 | 3 元素 × 起手／命中／持續／大招／護盾 |
| 命中回饋 | 4 | 金屬、肉體、護盾、Miss |
| 疼痛 | 4 | 心跳加快、疼痛滿、用藥成功、用藥中斷 |
| 環境 | 15 | 風、鳥、樹葉、噴泉、腳步（石／草／木） |
| NPC | 10 | 問候、教學、驚訝、再見、學生閒聊 |
| Boss | 8 | 咆哮、重擊、吐息、召喚、階段轉換、死亡 |
| 系統 | 10 | 存檔、載入、連線、錯誤、成就 |
| 音樂轉場 | 5 | 淡入、淡出、戰鬥進、戰鬥出、勝利 |
| 預留 | 8 | 活動、季節 |

**命名**：`sfx_combat_sword_hit_01`、`sfx_ability_water_cast_01`、`sfx_ui_confirm_01`。

## 4. 動態音樂

```text
Explore ──進入學院──> Academy ──靠近敵人 3 秒──> Combat
   ↑                      │                        │
   └──── 離開 8 秒 ────────┴──── 脫離 8 秒 ─────────┘
Combat ──Boss 出現──> Boss ──擊敗──> Victory（4 秒）──> Academy
```

- 切換用 2 秒 crossfade；不要硬切。
- 戰鬥音樂只在地面戰鬥；選單／課程降低音量（ducking -6dB）。
- Boss 音樂優先級最高；死亡時淡出。
- 音樂不因區域頻繁切換；同一區域至少播放 30 秒再換。
- 玩家可在設定關閉音樂／調整音量。

## 5. 3D 音效

- 腳步、NPC 語音、技能命中、環境物件用 `AudioEmitter` 掛在 Attachment。
- 最大距離：腳步 30 studs、NPC 40、技能 60、Boss 120。
- 同時最多 20 個 3D Emitter；超過用物件池／優先級。
- 室內加 `AudioReverb`（小房間）；室外不加。
- 水下／洞穴（未來）用 `AudioEqualizer` 低通。

## 6. 上傳規格

| 項目 | 規格 |
|---|---|
| 格式 | `.mp3`、`.ogg`、`.wav`、`.flac` |
| 大小 | <20 MB |
| 長度 | <7 分鐘 |
| 取樣率 | ≤48 kHz |
| 聲道 | mono／stereo／5.1 |
| 響度 | -16 LUFS（整合），峰值 -1 dBTP |
| 循環 | 無縫 loop；提供 loop point |
| 命名 | `mus_academy_day_v1`、`sfx_ui_click_01` |

- 上傳到 Creator Dashboard／Asset Manager；通過審核後取得 Asset ID。
- 音訊隱私：預設 private；只授權給本體驗。
- 匯入額度：未驗證 100 個/30 天；ID 驗證 2,000 個/30 天。**先做 ID 驗證**，否則 120 個 SFX 會卡。
- 音樂若要在體驗詳情頁顯示，需符合 Roblox 歌曲條件（長度、播放數、帳號年齡、ID 驗證、同意 Audio Terms）。

## 7. 製作流程

```text
作曲／音效設計（DAW：MuseScore / MixPad / 其他）
  → 匯出 stems（音樂）或單檔（SFX）
  → 檢查長度、響度、loop
  → 上傳 Roblox → 取得 Asset ID
  → 寫入 AudioCatalog（src/shared/definitions/Audio.lua）
  → 在 Studio 測試 2D／3D
  → 調整音量、距離、優先級
  → 記錄在 assets/manifest.csv
```

- 音樂先用 8 首；每首 60–120 秒，loop 要順。
- SFX 先做「必要 30 個」，不要一次做 120 個。
- 原創或合法授權；保留授權證明。
- 不用未授權的流行音樂／遊戲原聲。

## 8. 實作（客戶端）

```lua
-- AudioController（Phase 1 示意）
AudioController:PlayMusic("mus.academy_day", { fade = 2 })
AudioController:PlaySFX("sfx_ui_confirm_01", { bus = "UI" })
AudioController:Play3D("sfx_combat_sword_hit_01", attachment, { distance = 60 })
AudioController:SetBusVolume("Music", 0.6)
```

- 伺服器只送「事件」（哪個技能、哪個位置），客戶端決定播放哪個音效。
- 音效 Asset ID 在 `AudioCatalog`；不要寫死在多處。
- 物件池：預建 10 個 AudioPlayer／Emitter，重複使用。
- 設定變更即時套用；不重啟。

## 9. 混音與優先級

| 類別 | 預設音量 | 優先級 |
|---|---|---|
| Music | 60% | 低 |
| SFX | 80% | 中 |
| UI | 70% | 高 |
| Voice | 80% | 高 |
| Ambient | 50% | 低 |

- 戰鬥時音樂 ducking -3dB；對話 -6dB。
- 同時超過 20 個音效 → 丟棄最低優先級。
- 避免尖峰 clipping；用 `AudioFader` 限幅（或 `AudioCompressor`）。

## 10. 驗收（Phase 8）

- [ ] 8 首音樂可循環、可 crossfade、可調音量。
- [ ] 30 個必要 SFX 可播放；3D 有距離感。
- [ ] 戰鬥／Boss 音樂切換正確；勝利後回到學院。
- [ ] 手機同時 20 個音效不掉幀。
- [ ] 所有音訊有 Asset ID、manifest、授權紀錄。
- [ ] 上傳額度足夠（ID 驗證）。

## 11. 待確認

- [ ] 音樂由 Season 作曲還是外包？目前共同。
- [ ] 是否要 NPC 語音（`AudioTextToSpeech`）？Phase 8 評估。
- [ ] 是否要自訂音樂播放器（玩家選曲）？不做。
- [ ] 是否要 5.1 混音？目前 stereo。
- [ ] 是否要把 OST 上架 Roblox 歌曲頁？需符合條件，可選。
