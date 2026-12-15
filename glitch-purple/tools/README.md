# Tools

| 檔案 | 用途 | 狀態 |
|---|---|---|
| `validate_phase0.py` | 驗證 CSV／JSON／Markdown 連結與 Phase 0 結構 | Phase 0 完成 |
| `validate_syntax.py` | 驗證 JSON／TOML／OpenAPI YAML 語法 | Phase 0 完成 |
| `check_simplified.py` | 檢查文件中的簡體字（繁體中文一致性） | Phase 0 完成 |
| `md_to_docx.py` | `docs/*.md` → 同名 `.docx` 副本（Word 可開） | Phase 0 完成 |
| `check_docx.py` | 驗證 docx 與 markdown 的標題／表格／清單數一致 | Phase 0 完成 |
| `publish_wic_web.py` | 把本地 `glitch-purple/` 同步到 GitHub `WIC-web/glitch-purple/` 並 push | 2026-12-16 新增 |
| `export_balance.py` | CSV → Luau definitions（Phase 1） | 待做 |
| `export_public_codex.py` | 遊戲 Codex → 網站 JSON（Phase 5） | 待做 |
| `check_ids.py` | 跨檔案 ID 檢查（可合併到 validate） | 待做 |
| `localize.py` | 字串匯出／匯入（Phase 8） | 待做 |

## 執行

```powershell
python tools/validate_phase0.py
python tools/validate_syntax.py
python tools/check_simplified.py
```

腳本只使用 Python 標準庫，不需要安裝套件。

## Markdown → Word

```powershell
# 需要 python-docx（DSH 內建 runtime 已包含）
python tools/md_to_docx.py          # 轉換 docs/ 下全部 *.md
python tools/md_to_docx.py 02 07    # 只轉換指定編號
python tools/check_docx.py          # 驗證 docx 與 md 一致
```

- `.md` 是來源，`.docx` 是副本；改內容請改 `.md` 再重新轉換。
- 轉換支援標題、段落、引用、清單、任務清單、表格、程式碼區塊、粗體／行內程式碼／連結。
- 每個 docx 第一行有可編輯的「官方網站」文字：`wishcontract.dpdns.org`（不嵌入超連結）。

## 發佈文件到 GitHub（WIC-web）

```powershell
# 先重新產生 docx，再一次同步、commit、push
python tools/md_to_docx.py
python tools/publish_wic_web.py "docs: 更新說明"
```

- 本地只需要保留一個 `glitch-purple/` 資料夾；腳本會自動 clone `WIC-web` 到暫存目錄、同步、push、再清除暫存目錄。
- 會自動排除 `.gitignore` 所列的產物（`build/`、`backups/`、`sourcemap.json`、`__pycache__/`、Roblox 二進位檔等）。
- 需要 `git` 在 PATH，且已存放可 push `https://github.com/Tianci-Sky/WIC-web.git` 的 GitHub 憑證。
