# 02 — 戰鬥設計：普攻、武器、異能三線

> 狀態：Phase 0 定案（數值為第一版，Phase 3 試玩後調整）｜擁有者：Sky＋共同｜最後更新：2026-11-28

## 1. 目標與非目標

**目標**
- 讓「普攻模式」「武器」「異能」是三條可獨立理解、可組合的線，而不是三個互相搶按鍵的技能欄。
- 戰鬥手感：輸入即時、命中回饋清楚、有攻防節奏、手機也能操作。
- 伺服器權威：客戶端只送輸入與瞄準，不送傷害結果。
- 可調數值：所有 frame data、傷害、冷卻都在 `design/balance/*.csv`，不改程式就能調。

**非目標**
- 不做格鬥遊戲級的 frame 精確連段（不做 1 frame link）。
- 不做客戶端 rollback 網路同步（PvE 不需要；PvP 用 100ms 位置回看）。
- 不做武器耐久、隨機副詞條、付費數值。
- 不把異能做成普攻的附屬品：異能有自己的冷卻、能量、技能欄。

## 2. 三線架構

```text
玩家輸入
  │
  ├─ BasicAttackController ──→ BasicAttackService ──→ CombatService
  │       （連段、動畫）          （模式、frame、解鎖）      （傷害、防禦、狀態）
  │
  ├─ WeaponController ──────→ WeaponService ───────→ CombatService
  │       （裝備、切換）          （數值、被動、相容性）
  │
  └─ AbilityController ─────→ AbilityService ──────→ CombatService
          （4 技能、冷卻）         （異能、技能、能量）
```

### 2.1 責任邊界

| 線 | 擁有 | 不擁有 |
|---|---|---|
| Basic Attack | 連段順序、動畫、命中窗口、距離、擊退、空中／蓄力、精通 | 武器數值、異能技能、傷害公式 |
| Weapon | 攻擊力、速度、防禦、被動、外觀、升級、與模式的相容性 | 連段動作、技能效果 |
| Ability | 異能資料、4 技能、冷卻、能量、元素、施法流程 | 普攻連段、武器數值 |
| Combat | 傷害公式、防禦、格擋／閃避、狀態、反應、PvP 規則、死亡 | 各線的內容資料 |

### 2.2 對外介面（Phase 1 實作）

```lua
-- BasicAttackService
BasicAttackService:GetEquippedStyle(player): string
BasicAttackService:IsUnlocked(player, styleId): boolean
BasicAttackService:RequestAttack(player, comboIndex, aim): boolean

-- WeaponService
WeaponService:GetEquipped(player): WeaponInstance?
WeaponService:IsCompatible(styleId, weaponDef): boolean
WeaponService:Equip(player, weaponId): boolean

-- AbilityService
AbilityService:GetLoadout(player): { string? }
AbilityService:Cast(player, slot, aim): boolean

-- CombatService
CombatService:ResolveHit(attacker, target, hitData): DamageResult
CombatService:ApplyStatus(target, statusId, stacks, duration): ()
```

**硬規則**
1. 同一時間只裝備一種普攻模式；切換只能在非戰鬥狀態（5 秒未受傷／未攻擊）或安全區。
2. 武器必須與模式相容；徒手可用拳套或不用武器；弓需要弓；法杖需要法杖。
3. 異能 4 格，與普攻分開；施法有 0.3 秒全域冷卻；受擊硬直中不能施法。
4. 所有傷害、治療、護盾、狀態都由伺服器計算；客戶端只做預測動畫與特效。
5. 任何一線的資料修改都要通過 `DefinitionValidator`（Phase 1）。

## 3. 資源與屬性

| 屬性 | 基礎 | 成長 | 說明 |
|---|---|---|---|
| HP | 100 | +8/level | 死亡後 5 秒在最近安全點重生 |
| Energy | 100 | +2/level | 技能消耗；+8/s；休息 +20/s |
| Stamina | 100 | +1/level | 閃避、格擋、衝刺；+15/s |
| Attack | 10 | +0.8/level | 影響技能與部分普攻 |
| Defense | 10 | +0.6/level | 減傷公式 |
| Crit Chance | 5% | 裝備 | 上限 50% |
| Crit Damage | 150% | 裝備 | 上限 200% |
| Move Speed | 16 studs/s | 裝備 | 衝刺 24（耗 Stamina） |

**防禦減傷**：`100 / (100 + defense)`。Defense 10 → 約 9.1% 減傷；Defense 50 → 33.3%；Defense 100 → 50%。不做線性免傷。

## 4. 傷害公式

```lua
-- 普攻
basicHit = styleHit.base + weapon.power * styleHit.weaponScale

-- 技能
attackPower = 10 + weapon.power * skill.weaponScale + (level - 1) * 0.8
raw         = skill.base + attackPower * skill.scaling
damage      = raw
            * (100 / (100 + defense))
            * reactionMultiplier
            * (1 + masteryRank * 0.01)
            * math.clamp(0.95 + rng:NextNumber() * 0.10, 0.95, 1.05)
            * pvpScale
```

- `reactionMultiplier`：一般 1.0；觸發反應 1.2–1.5；抗性 0.8。
- `masteryRank`：F=0、E=1、D=2、C=3、B=4、A=5、S=6；每級 +1% 傷害。
- `pvpScale`：PvE 1.0；PvP 0.45；治療 0.6。
- `weaponScale` 是每個 style／skill 的程式調校常數；Phase 0 的 CSV 只列 review 用數值，Phase 3 在 `definitions` 補齊。
- 暴擊：`damage * 1.5`，只作用於直接傷害，不作用於 DoT。
- **範例**：Lv1、練習長劍（power 8）、單手劍、Defense 10、潮刃（base 6、scaling 0.9）→ attackPower = 18；raw = 6 + 16.2 = 22.2；damage ≈ 20.2。

## 5. 普攻模式與 Frame Data

| ID | 名稱 | 連段 | 總時長 | 範圍（studs） | Lv1 基礎傷害 | 擊退 | 空中 | 蓄力 | 教官 | 首發 |
|---|---|---|---|---|---|---|---|---|---|---|
| style.unarmed | 徒手格鬥 | 4 | 1.8s | 3.5 | 8 / 8 / 12 / 18 | 低 | 有 | 無 | npc.trainer.unarmed | ✅ |
| style.one_hand | 單手劍術 | 3 | 2.0s | 4.5 | 13 / 14 / 26 | 中 | 有 | 有 | npc.trainer.sword | ✅ |
| style.bow | 弓術 | 1 蓄力 | 1.2s | 60 | 30–70 | 低 | 無 | 有 | npc.trainer.bow | ✅ |
| style.staff | 法杖攻擊 | 1 | 1.4s | 40 | 28（小 AoE） | 低 | 無 | 有 | npc.trainer.staff | ✅ |
| style.dual | 雙持武器 | 5 | 2.2s | 3.8 | 8×5 | 低 | 有 | 無 | npc.trainer.dual | Phase 8 |
| style.polearm | 長柄武器 | 3 | 2.6s | 6.5 | 16 / 18 / 31 | 高 | 無 | 有 | npc.trainer.polearm | Phase 8 |

### 5.1 連段規則

- **輸入緩衝**：0.25 秒；在收招前按下一擊會排隊。
- **取消窗口**：每段最後 20% 時間可用閃避取消；不能用技能取消普攻（避免無限接技）。
- **收招**：每段有 0.15–0.3 秒收招；收招中不能移動（可被擊中）。
- **空中攻擊**：徒手、單手劍、雙持可在空中使用；落地有 0.2 秒硬直。
- **蓄力**：弓、法杖、長柄、單手劍可蓄力 0.6 秒，傷害 +60%，蓄力中移動 -50%。
- **命中停頓**：命中時 0.05 秒 hit-stop（客戶端視覺；不影響伺服器判定）。
- **多目標**：普攻預設單體；長柄、法杖小 AoE 最多 3 個目標。

### 5.2 精通

| 等級 | 所需精通 XP | 解鎖 |
|---|---|---|
| F | 0 | 基礎連段 |
| E | 500 | 被動 +1% 傷害 |
| D | 1,500 | 第二套連段外觀 |
| C | 4,000 | 技巧 1（例：劍氣） |
| B | 9,000 | 被動 +2% 攻速 |
| A | 18,000 | 技巧 2（例：格擋反擊） |
| S | 35,000 | 稱號＋特效 |

精通 XP 來源：命中（+2）、完成課程（+150）、訓練場任務（+100）、擊敗敵人（+20）。**不做精通下降**。

### 5.3 學習流程

```text
玩家找教官 → 查看可學模式 → 選擇 → 教官示範（5 秒）
→ 玩家練習（命中 5 次）→ 考核（30 秒內完成 3 連段）
→ 解鎖 → 可裝備 → 存檔
```

## 6. 命中判定與伺服器驗證

1. 客戶端送 `Combat_Attack(styleId, comboIndex, aimDirection)`；不送目標、不送傷害。
2. 伺服器檢查：玩家存活、非硬直、模式已解鎖、comboIndex 合法、冷卻、距離、方向長度有限、速率 ≤8/s。
3. 伺服器用角色當前位置 + 100ms 位置歷史（ring buffer 1 秒）建立 hitbox：
   - 近戰：`GetPartBoundsInBox` / `Spherecast`，範圍 +2 studs 容差。
   - 遠程：射線／投射物，伺服器模擬，客戶端只顯示軌跡。
4. 對每個候選目標：檢查存活、無敵幀、同一攻擊不重複命中、LOS 射線、垂直 ±4 studs、目標數上限。
5. 套用傷害、狀態、擊退；回傳 `Combat_HitConfirmed` 給攻擊者與受擊者。
6. 客戶端播放命中 VFX／音效；若伺服器拒絕，不顯示傷害數字（可顯示「Miss」）。

**容差**：PvE 距離 +2 studs；PvP +1.5 studs；延遲 >250ms 的玩家不給額外補償，只放寬 0.5 studs。**絕不接受客戶端傳來的「我打中了」或傷害數字。**

## 7. 防禦：格擋、招架、閃避

| 動作 | 消耗 | 效果 | 冷卻 | 備註 |
|---|---|---|---|---|
| 格擋 | 10 Stamina/s | 正面 120° 減傷 60% | 無 | 移動 -40%；破防後 1 秒硬直 |
| 招架 | 格擋中按下 | 0.2 秒窗口內受擊 → 反擊硬直 1.2 秒 | 8s | 只對近戰；Boss 有抗性 |
| 閃避 | 25 Stamina | 0.35 秒無敵幀、位移 12 studs | 2.5s | 方向輸入；空中一次 |
| 翻滾 | 20 Stamina | 解除緩速 | 3s | 不做無敵 |

**Poise**：100；輕擊 -10、重擊 -30、Boss 大招 -60；歸零 → 硬直 1 秒、受傷 +20%。Poise 5 秒未受擊開始回復。

## 8. 狀態與元素反應

| 狀態 | 效果 | 持續 | 疊加 |
|---|---|---|---|
| 濕 | 雷傷 +20%、移速 -10% | 6s | 刷新 |
| 燃燒 | 5 dmg/s | 4s | 最多 3 層 |
| 導電 | 額外 15% 雷傷、連鎖 1 個目標 | 瞬間 | 6s 內同目標一次 |
| 凍結 | 定身 1.5s | 1.5s | 遞減 |
| 護盾 | 吸收 X 傷害 | 8s | 取最高 |
| 加速 | 移速 +15% | 5s | 刷新 |
| 虛弱 | 傷害 -15% | 6s | 刷新 |

**反應**
- 濕 + 雷 = **導電**：+30% 雷傷，連鎖 1 個 nearby（8 studs）。
- 燃燒 + 風 = **擴散**：燃燒傳給 8 studs 內最多 2 個目標。
- 凍結 + 鈍擊 = **碎裂**：+50% 傷害，移除凍結。
- 濕 + 燃燒 = **蒸氣**：目標命中率 -20%（PvE 用；PvP 改成 -10% 移速）。

## 9. 異能系統

### 9.1 資料結構

```lua
type AbilityDef = {
  id: string,              -- ability.water.tide
  element: string,         -- water / fire / lightning
  name: string,
  tier: number,
  passive: string?,
  skills: { SkillDef },    -- 4 個
  unlock: string,
}

type SkillDef = {
  id: string,
  slot: number,            -- 1..4
  kind: "melee" | "projectile" | "aoe" | "buff" | "dash",
  base: number,
  scaling: number,
  weaponScale: number,
  cooldown: number,
  energy: number,
  castTime: number,
  range: number,
  radius: number,
  status: string?,
  animId: string,
  vfxId: string,
  sfxId: string,
}
```

### 9.2 施法流程

```text
輸入 slot → 客戶端檢查 UI 冷卻 → 送 Ability_Cast(slot, aim)
→ 伺服器檢查：存活、非硬直、技能已解鎖、能量、冷卻、距離
→ 扣能量、設冷卻 → 播放施法動畫 → 命中判定
→ 回傳結果 → 客戶端 VFX/SFX → 更新 HUD
```

- 施法時間 0.2–0.8 秒；可被硬直打斷（返還 50% 能量）。
- 全域冷卻 0.3 秒；大招有 1 秒施法前搖。
- 技能升級：+1 級 +5% 基礎傷害；上限 10 級；材料來自課程／Boss。

### 9.3 首發三套異能

| 異能 | 技能 1 | 技能 2 | 技能 3 | 技能 4（大招） | 被動 |
|---|---|---|---|---|---|
| ability.water.tide（水） | 潮刃：近戰扇形 22，6s，15E | 水彈：遠程 16，3s，10E | 潮汐守護：護盾 30，12s，25E | 漩渦：AoE 45，30s，50E | 命中回 2 能量 |
| ability.fire.ember（火） | 燼斬：近戰 24，6s，15E | 火焰彈：遠程 19，3s，10E | 灰燼步：衝刺＋燃燒，10s，20E | 煉獄：AoE 50，30s，50E | 燃燒 +5% 傷害 |
| ability.lightning.storm（雷） | 電弧突刺：近戰 21，5s，15E | 連鎖電光：遠程 14×3，8s，20E | 電場護壁：護盾 25＋反傷，14s，25E | 落雷：AoE 55，35s，50E | 導電 +10% |

### 9.4 許願與異能

- 玩家輸入 ≤60 字；系統匹配元素／距離／角色／氣質／視覺，給 1 個異能。
- 每 24 小時可許願 1 次；重抽道具只能遊戲內取得。
- 重複異能 → 轉為該異能精通碎片；不抽取付費隨機。
- 詳細流程見 `05-WISH-AI.md`。

## 10. 武器

| ID | 名稱 | 稀有度 | 相容模式 | Power | Speed | Defense | 被動 | 來源 | 首發 |
|---|---|---|---|---|---|---|---|---|---|
| weapon.training_blade | 練習長劍 | Common | one_hand | 8 | 1.00 | 2 | 無 | 新手任務 | ✅ |
| weapon.academy_staff | 學院法杖 | Common | staff | 7 | 1.00 | 0 | +5 能量上限 | 魔法基礎課 | ✅ |
| weapon.practice_bow | 練習弓 | Common | bow | 9 | 0.95 | 0 | 無 | 商店 300 金 | ✅ |
| weapon.gauntlets | 格鬥拳套 | Common | unarmed | 6 | 1.10 | 3 | 連段末擊 +10% | 徒手考核 | ✅ |
| weapon.moonlit_blade | 月輝長劍 | Epic | one_hand | 18 | 1.05 | 3 | 夜間 +8% 傷害 | Boss／抽取 | ✅ |
| weapon.rift_staff | 裂隙法杖 | Epic | staff | 16 | 1.00 | 2 | 技能命中 10% 回復 5 能量 | Boss／抽取 | ✅ |
| weapon.duelist_daggers | 決鬥者雙匕 | Rare | dual | 10 | 1.15 | 0 | 流血 | Phase 8 | Phase 8 |
| weapon.apprentice_halberd | 見習長柄 | Rare | polearm | 12 | 0.90 | 4 | 範圍 +1 | Phase 8 | Phase 8 |

- 升級 +0～+10：每級 +4% Power、+1 Defense；消耗金幣＋材料；不隨機。
- 外觀（skin）只改模型／特效，不改數值。
- 武器不能在交易系統流通（首發無交易）。

## 11. PvP 規則（Phase 7）

- 只在競技場；雙方同意；校園與訓練場不開 PvP。
- 1v1／3v3；5 分鐘；等級分組 1–10、11–20、21–30、31–50。
- 傷害 ×0.45、治療 ×0.6；無消耗品；場外 Buff 失效。
- 禁用：Boss 掉落特殊效果、活動限定增益。
- 獎勵：競技點＋外觀；每日上限，避免刷分。
- 斷線判負；消極比賽可檢舉。

## 12. Boss：裂隙獸（Rift Beast）

| 項目 | 內容 |
|---|---|
| ID | boss.rift_beast |
| 等級 | 10 |
| HP | 3,000 |
| 位置 | 訓練場深處（Phase 7 移到學院地下） |
| 階段 | 100–70%、70–40%、40–0% |
| 技能 | 裂隙重擊（前方 AoE）、紫焰吐息（扇形）、召喚微光（2 隻）、相位衝擊（直線）、狂暴（15% 以下攻速 +30%） |
| 機制 | 每次階段轉換無敵 2 秒、清除負面；召喚物存在時 Boss 減傷 20% |
| 獎勵 | 金幣 300、願望碎片 10、Codex、Badge；月輝長劍 3%、裂隙法杖 2% |
| 每週首殺 | 額外 10 碎片、外觀箱 |

**設計原則**：每個技能都有 0.8 秒以上預警；不做出身即秒殺；單人可打但組隊更穩；失敗給提示（「打斷召喚」）。

## 13. 動畫、VFX、音效鉤子

- 每個 style／skill 有 `animId`、`vfxId`、`sfxId`；資料驅動，不寫死在程式。
- 動畫 30 FPS；命中帧由 `HitWindow` 標記；伺服器不依賴動畫事件。
- VFX 分三層：起手（0.2s）、命中、殘留；粒子上限 200／效果。
- 音效分層：揮擊、命中、元素、暴擊、護盾破裂。
- 相機震動可在設定關閉；色盲模式替換元素顏色。

## 14. 平衡與遙測

| 事件 | 用途 |
|---|---|
| combat.attack | 各模式使用率、命中率 |
| combat.skill_cast | 技能使用率、空放率 |
| combat.death | 死亡地點、等級、敵人 |
| combat.boss_attempt | 通關率、平均時長、階段 |
| combat.pvp_result | 勝率、職業分佈 |

每月看一次：哪個模式／技能使用率 <5% 或 >60%，就調整。**先調數值，不改機制。**

## 15. 驗收（Phase 3–4）

- [ ] 兩種普攻模式可學、可裝備、可連段；切換限制正確。
- [ ] 傷害只由伺服器計算；客戶端改不了數字。
- [ ] 格擋、招架、閃避、Poise 都有可感知的回饋。
- [ ] 水異能 4 技能可放、冷卻／能量正確、可打斷。
- [ ] 訓練假人與 1 隻訓練怪可被擊敗；死亡／重生正常。
- [ ] 手機 30 FPS、PC 60 FPS；無 memory leak。
- [ ] 外掛測試：改速度、改傷害、洗頻、重複命中都被拒。

## 16. 待確認

- [ ] 是否要保留 Poise（增加深度，但增加 UI 與平衡成本）。
- [ ] PvP 是否首發（目前 Phase 7；若砍，競技場也砍）。
- [ ] 弓／法杖的瞄準輔助強度（手機需要，PC 可能覺得太自動）。
- [ ] 暴擊是否只給裝備，不給等級（目前是）。
- [ ] 是否要讓普攻也能觸發元素（目前只有異能與武器被動）。
