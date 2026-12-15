# 02 — 戰鬥設計：普攻、武器、異能三線

> 狀態：Phase 0 定案（數值為第一版，Phase 3 試玩後調整）｜擁有者：Sky＋共同｜最後更新：2026-12-13

## 1. 目標與非目標

**目標**
- 讓「普攻模式」「武器」「異能」是三條可獨立理解、可組合的線，而不是三個互相搶按鍵的技能欄。
- 戰鬥手感：輸入即時、命中回饋清楚、有攻防節奏、手機也能操作。
- 伺服器權威：客戶端只送輸入與瞄準，不送傷害結果。
- 可調數值：所有 frame data、傷害、冷卻都在 `design/balance/*.csv`，不改程式就能調。
- 隨著角色升級，普攻及攻擊連招可逐步簡單化，不需要按那麽多按鍵就放出技能（像宏一樣）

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
  │       （連段、動畫）          （模式、frame、解鎖）      （傷害、防禦、疼痛）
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
| Basic Attack | 連段順序、動畫、命中窗口、距離、擊退、空中／蓄力、重擊 | 武器數值、異能技能、傷害公式 |
| Weapon | 攻擊力、速度、防禦、被動、外觀、升級、與模式的相容性 | 連段動作、技能效果 |
| Ability | 異能資料、4 技能、冷卻、能量、元素、施法流程 | 普攻連段 |
| Combat | 傷害公式、防禦、格擋／閃避、疼痛、PvP 規則、死亡 | 各線的內容資料 |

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
CombatService:GetPain(player): PainState
CombatService:ConsumePainkiller(player): boolean
```

**硬規則**
1. 同一時間只裝備一種普攻模式；切換只能在非戰鬥狀態（5 秒未受傷／未攻擊）或安全區。
2. 武器必須與模式相容；徒手可用拳套或不用武器；弓需要弓；法杖需要法杖。
3. 異能 4 格，與普攻分開；施法有 0.3 秒全域冷卻；受擊硬直中不能施法。
4. 所有傷害、治療、護盾、疼痛都由伺服器計算；客戶端只做預測動畫與特效。
5. 任何一線的資料修改都要通過 `DefinitionValidator`（Phase 1）。

## 3. 資源與屬性

| 屬性 | 基礎 | 成長 | 說明 |
|---|---|---|---|
| HP | 100 | 固定值 | 死亡後 5 秒在最近安全點重生（如大門廣場；競技場死亡則在競技場重生點） |
| Energy | 100 | +2/level | 技能消耗；+8/s；休息 +20/s |
| Stamina | 100 | +1/level | 閃避、格擋、衝刺；+15/s |
| Attack | 10 | +0.8/level | 影響技能與部分普攻 |
| Defense | 10 | +0.6/level | 減傷公式 |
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
            * (1 + masteryRank * 0.01)
            * math.clamp(0.95 + rng:NextNumber() * 0.10, 0.95, 1.05)
            * pvpScale
```

- `masteryRank`：F=0、E=1、D=2、C=3、B=4、A=5、S=6；每級 +1% 傷害。
- `pvpScale`：PvE 1.0；PvP 0.45；治療 0.6。
- `weaponScale` 是每個 style／skill 的程式調校常數；Phase 0 的 CSV 只列 review 用數值，Phase 3 在 `definitions` 補齊。
- **範例**：Lv1、練習長劍（power 8）、單手劍、Defense 10、潮刃（base 6、scaling 0.9）→ attackPower = 18；raw = 6 + 16.2 = 22.2；damage ≈ 20.2。
- **疼痛結算**：實際扣血後立即計算疼痛值，規則見 §7.1；疼痛與 Poise 各自獨立結算。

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

| 動作 | 消耗 | 效果 | 疼痛 | 冷卻 | 備註 |
|---|---|---|---|---|---|
| 格擋 | 10 Stamina/s | 正面 120° 減傷 60% | 吸收疼痛 ×0.5 | 無 | 移動 -40%；破防後 1 秒硬直、+15 疼痛 |
| 招架 | 格擋中按下 | 0.2 秒窗口內受擊 → 反擊硬直 1.2 秒 | ×0（完全不累積） | 8s | 只對近戰；Boss 有抗性 |
| 閃避 | 25 Stamina | 0.35 秒無敵幀、位移 12 studs | 無（無敵不扣 HP） | 2.5s | 方向輸入；空中一次 |
| 翻滾 | 20 Stamina | 解除緩速 | 無 | 3s | 不做無敵 |

**Poise**：100；輕擊 -10、重擊 -30、Boss 大招 -60；歸零 → 硬直 1 秒、受傷 +20%。Poise 5 秒未受擊開始回復。

### 7.1 疼痛值（Pain）

這是一條**累積型控制資源**，不是狀態效果（本遊戲不做狀態與元素反應）。它補上「越打越危險、需要主動處理」的壓力：Poise 是短打斷，疼痛值是必須管理的長期資源。兩者各自獨立計算，同一次受擊會同時增加，但同時觸發時**劇痛僵直優先**，Poise 硬直被吞掉，不疊控。

所有常數在 `design/balance/pain.csv`，Phase 3 只調數值、不改機制。

#### 7.1.1 定位對照

| 系統 | 性質 | 觸發 | 時間 | 解除方式 | 回復 |
|---|---|---|---|---|---|
| Poise | 打斷動作 | 輕擊 -10／重擊 -30 | 1 秒硬直、受傷 +20% | 自動 | 5 秒沒被打就回 |
| 疼痛值 | 累積控制資源 | 實際扣 HP 就累積 | 滿 100 → 3 秒完全不能動 | 止痛藥／自動結束 | 3 秒後 -10/秒 |

#### 7.1.2 疼痛來源與計算

疼痛只在**實際扣除 HP** 時產生；被格擋吸收掉的部分不算。公式接在 §4 的 damage 之後，由 `CombatService` 在同一個權威路徑結算：

```lua
-- 接在 §4 damage 之後
actualDamage = math.min(target.HP, damage)   -- 實際扣血量
painGain = actualDamage * pain.perDamage * contextScale
target.Pain = math.clamp(target.Pain + painGain, 0, pain.maxPain)

if target.Pain >= pain.maxPain then
    CombatService:EnterPainStagger(target, pain.staggerDuration)
end
```

`contextScale` 依情境：

| 情境 | 係數 | 說明 |
|---|---|---|
| PvE 一般 | 0.5 | 只累積一半，避免新手被疼痛鎖死 |
| PvE 格擋成功 | 0.5 × 0.5 | 在 60% 減傷之上再减半 |
| PvE 招架成功 | 0 | 技術獎勵，完全不累積 |
| PvP 一般 | 1.0 | 全額；PvP 傷害本身已 ×0.45 |
| PvP 格擋成功 | 1.0 × 0.5 | — |
| 破防 | 額外 +15 | 不論 PvE／PvP 都再加 |
| 無敵幀／閃避成功／訓練假人 | 0 | 沒扣 HP 就沒疼痛 |

> **平衡備註**：PvP 一擊的原始傷害不可能到 100（已有 ×0.45 與減傷），上表用「100 原始傷害」只是極端示例。以 Lv1 練習長劍（Power 8）單發約 20 傷害為例，PvP 疼痛約 9（×0.45），約需 11 次命中才會滿 100——比早期估算寬鬆。若試玩覺得太快，第一個要調的是 `pain.pvp_scale`（1.0 → 0.7），不是機制。

#### 7.1.3 劇痛僵直（3 秒）

> **用語提醒**：疼痛值滿 = **僵直 3 秒**（短暫不能行動），**不是暈倒、不是昏迷**，不要做成倒地動畫或長時間失去意識。

- **完全不能**：移動、普攻、技能、格擋、招架、閃避、翻滾、切換武器。
- **唯一例外**：可以使用止痛藥，這是解除效果的唯一主動入口。
- **仍然可以被打**：HP 照扣，但僵直期間**不累積疼痛**（已經在付代價），且結束時疼痛歸零 + 1 秒免疫，避免被輕擊無限連鎖。
- **不疊 Poise**：僵直期間 Poise 不受影響，也不會被再次打斷。
- **自然回落**：最後一次受傷 3 秒後 -10/秒，約 10 秒清空，保留拉開距離喘息的空間。
- **死亡／重生**：疼痛值與僵直立即清零。
- **表現**：畫面邊緣暗角 + 心跳音加倍 + 手掣震動（可在設定關閉）；用「疼痛」不用「流血」，維持 13+／Mild 分級。

#### 7.1.4 止痛藥

止痛藥以**顆**為消耗單位，**一瓶 = 3 顆**。有兩種用途，共用同一套 1.5 秒讀條、6 秒成功冷卻：

| 用途 | 時機 | 消耗 | 效果 |
|---|---|---|---|
| 預防性減痛 | 疼痛 **未滿 100** | 1／2／3 顆（可選） | 當前疼痛值即時削減 25%／50%／75%（每顆 25%，上限 75%），不完全歸零 |
| 僵直解除 | 疼痛 **已滿、劇痛僵直中** | 1 顆 | 疼痛歸零、僵直立即解除、2 秒疼痛免疫 |

| 項目 | 設計 |
|---|---|
| ID | `item.painkiller`／止痛藥（顆） |
| 使用方式 | 按快捷鍵選擇吃 1–3 顆（手機長按選擇／PC 數字鍵），1.5 秒讀條（channel） |
| 中斷條件 | 讀條期間受到任何 HP 傷害（連擦傷也算）、被 Poise 硬直、或玩家主動閃避取消 |
| 中斷結果 | **已選顆數消耗且不退還**、疼痛不變（若僵直中則僵直繼續）、2 秒內不能再吃 |
| 成功後冷卻 | 6 秒（兩種用途共用） |
| 攜帶上限 | 3 瓶（= 9 顆）；快捷欄一屏顯示 3 顆 |
| 取得與價格 | 瓶裝 60 金（3 顆）；散裝 25 金/顆——散買 3 顆要 75 金，比瓶裝貴，鼓勵買瓶裝；醫務員每日 1 瓶（3 顆）免費 |

> **設計意圖**：未滿時吃是「預防投資」——花錢換疼痛條下降，但要承擔 1.5 秒讀條被打斷、不退顆的風險；滿了再吃則退化為「止血」，只能解僵直。玩家要權衡「現在吃省一點」還是「留到僵直時救命」。

**PvP 心理戰**：你想在僵直中吃藥，對手會盯著讀條補一刀逼你浪費顆數；未滿時吃藥也會被對手抓住讀條窗口。也可以假装吃藥騙對方交技能。這讓止痛藥不只是消耗品，而是可讀、可反制的動作。

#### 7.1.5 資料結構與 Remote

疼痛是**戰鬥狀態**，不進 Profile 存檔（重生即清）：

```lua
type PainConfig = {
  maxPain: number, perDamage: number,
  pveScale: number, pvpScale: number,
  blockScale: number, parryScale: number,
  guardBreakBonus: number,
  decayDelay: number, decayRate: number,
  staggerDuration: number, staggerImmunity: number,
  consumeTime: number, consumeCooldown: number,
  reliefPerPill: number,   -- 0.25（每顆削減 25%）
  reliefMaxPills: number,  -- 3（上限 75%）
}

type PainState = {
  value: number,            -- 0..100
  staggerUntil: number?,    -- server timestamp
  immuneUntil: number?,
  consumeUntil: number?,    -- 讀條中
  lastPainTime: number,
  pills: number,            -- 0..9（3 瓶 × 3 顆）
}
```

- Server → Client：`Pain_State(value)`、`Pain_StaggerStart(duration)`、`Pain_StaggerEnd`、`Pain_Consume(channel, duration)`、`Pain_ConsumeResult(success | interrupted)`
- Server → Client 另加：`Pain_ReliefResult(pills, reduction)`（未滿減痛的結算結果）
- Client → Server：`Pain_ConsumeRequest(pills)`（攜帶 `pills`＝1..3；伺服器驗證顆數、冷卻與狀態；客戶端不能自己清疼痛或改減少量）

## 8. 狀態與元素反應

此游戲不添加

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

- 施法時間 0.2–0.8 秒；不能被打斷
- 全域冷卻 0.3 秒；大招有 2-3 秒施法前搖。
- 技能升級：1–10 級（沿用 `06-PROGRESSION-ECONOMY.md`／`07-DATA-PERSISTENCE.md` 的既定設定）；每級 +5% 基礎傷害；材料「精通碎片」來自課程／Boss／重複異能。特效與美術随等级提升（原始 v1/v2 構想已合併至此）。

### 9.3 首發三套異能

| 異能 | 技能 1 | 技能 2 | 技能 3 | 技能 4（大招） | 被動 |
|---|---|---|---|---|---|
（暫時擱置）

### 9.4 許願與異能

- 玩家輸入 ≤60 字；系統匹配元素／距離／角色／氣質／視覺，給 1 個異能。
- 每 24 小時可許願 1 次；完成每日任務可重抽並刷新所有效果。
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
| weapon.duelist_daggers | 決鬥者雙匕 | Rare | dual | 10 | 1.15 | 0 | 疼痛 | Phase 8 | Phase 8 |
| weapon.apprentice_halberd | 見習長柄 | Rare | polearm | 12 | 0.90 | 4 | 範圍 +1 | Phase 8 | Phase 8 |

- 升級 +0～+10：每級 +4% Power、+1 Defense；消耗金幣＋材料；不隨機。
- 外觀（skin）只改模型／特效，不改數值。
- 武器不能在交易系統流通（首發無交易）。

## 11. PvP 規則（Phase 7）

- 只在競技場；雙方同意。校園與訓練場是安全區，不開 PvP（見 `01-VISION-LOOP.md`／`04-WORLD-ART.md`）。
- 1v1／3v3；5 分鐘；等級分組（以 1–50 級上限為前提）：1–10、11–20、21–30、31–40、41–50。
- 傷害 ×0.45、治療 ×0.6；無消耗品；場外 Buff 失效。
- 禁用：Boss 掉落特殊效果、活動限定增益。
- 獎勵：競技點＋外觀；每日上限，避免刷分。
- 斷線判負；消極比賽可檢舉。

## 12. Boss：（暫時擱置）|



## 13. 動畫、VFX、音效鉤子

- 每個 style／skill 有 `animId`、`vfxId`、`sfxId`；資料驅動，不寫死在程式。
- 動畫 30 FPS；命中帧由 `HitWindow` 標記；伺服器不依賴動畫事件。
- VFX 分三層：起手（0.2s）、命中、殘留；粒子上限 200／效果。
- 音效分層：揮擊、命中、元素、護盾破裂。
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
- [ ] 格擋、招架、閃避都有可感知的回饋。
- [ ] 疼痛值隨實際扣血累積；格擋 ×0.5、招架 ×0、PvE ×0.5 正確；無扣血不累積。
- [ ] 疼痛滿 100 → 3 秒完全僵直；僵直中不能移動／攻擊／閃避，但可用止痛藥。
- [ ] 止痛藥以顆計，1.5 秒讀條可被打斷；中斷消耗顆數且不退還，2 秒冷卻。
- [ ] 未滿時吃 1／2／3 顆即時削減當前疼痛 25%／50%／75%（上限 75%）；已滿時吃 1 顆解除僵直並歸零。
- [ ] 僵直中不累積疼痛、結束後清零 + 1 秒免疫；PvP 無法無限連鎖。
- [ ] 自然回落 3 秒後 -10/秒；死亡／重生清零；客戶端改不了疼痛值。
- [ ] 異能 4 技能可放、冷卻／能量正確、施法不可打斷。
- [ ] 訓練假人與 1 隻訓練怪可被擊敗；死亡／重生正常。
- [ ] 手機 30 FPS、PC 60 FPS；無 memory leak。
- [ ] 外掛測試：改速度、改傷害、洗頻、重複命中都被拒。

## 16. 確認

- [是 ] 是否要保留 Poise（增加深度，但增加 UI 與平衡成本）。
- [是 ] PvP 是否首發（目前 Phase 7；若砍，競技場也砍）。
- [ 只在手機] 弓／法杖的瞄準輔助強度（手機需要，PC 可能覺得太自動）。
- 此游戲暫時不加暴擊系統
