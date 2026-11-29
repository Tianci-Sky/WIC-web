# Tests

Phase 1 起放入單元與整合測試。

## 目標

- 純邏輯（傷害、許願匹配、資料遷移、經濟、評分）用 Jest-Lua／Lune 測試，不依賴 Roblox 全域。
- Roblox 整合測試用 Studio 測試 place，不連正式 DataStore。
- 每次 PR 跑 CI；每次 Phase 結束跑手動測試清單。

## 結構（Phase 1）

```text
tests/
├─ Combat/
│  ├─ DamageMath.spec.lua
│  └─ StatusReaction.spec.lua
├─ Wish/
│  └─ Matcher.spec.lua
├─ Data/
│  └─ Migrations.spec.lua
├─ Economy/
│  └─ GachaPity.spec.lua
└─ Academy/
   └─ ExamScoring.spec.lua
```

## 執行

```powershell
# Phase 1 驗證後
lune run tests
```

> 目前 Phase 0 只有文件與資料，測試由 `tools/validate_phase0.py` 負責。
